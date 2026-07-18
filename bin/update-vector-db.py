#!/usr/bin/env python3
"""Build/refresh a local sparse TF-IDF + lexical search index over a set of
source-root folders.

Cross-platform rewrite of ai-orchestration/scripts/update-vector-db.ps1 (kept
for reference during the migration; this script's behavior matches it,
including output file shapes, so it is a drop-in replacement able to read
and be read by the same index format).

Usage:
    python3 update-vector-db.py --index-dir <path> --sources-config <path> [--chunk-size 2400] [--overlap 300]

This script is portable: it has no knowledge of any specific project's folder
layout. Callers supply --sources-config (a JSON file listing source roots to
index) and --index-dir (where to write the generated index). See
scripts/README.md for the config file shape.
"""

import argparse
import hashlib
import json
import math
import os
import re
import sys
from datetime import datetime, timezone

STOP_WORDS = {
    "the", "and", "for", "with", "that", "this", "from", "into", "will", "should",
    "would", "could", "when", "where", "what", "then", "than", "are", "was",
    "were", "has", "have", "had", "not", "but", "all", "any", "can", "its",
    "our", "you", "your", "use", "using", "used", "later", "phase", "current",
    "future", "planned", "plan", "file", "files",
}

DEFAULT_EXCLUDED_SEGMENTS = ["\\bin\\", "\\obj\\"]

TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9_.-]{1,}")
HEADING_RE = re.compile(r"^\s*#\s+(.+?)\s*$", re.MULTILINE)
CLASS_RE = re.compile(
    r"^\s*(public\s+)?(sealed\s+|abstract\s+|static\s+)?(class|record|interface|enum)\s+([A-Za-z0-9_]+)",
    re.MULTILINE,
)

REDACTION_PATTERNS = [
    (re.compile(r'(password\s*=\s*)[^;,"\s]+', re.IGNORECASE), r"\1<redacted>"),
    (
        re.compile(
            r'("?(?:password|clientsecret|client_secret|secret|accesskey|accountkey|sharedaccesskey)"?\s*[:=]\s*")[^"]+',
            re.IGNORECASE,
        ),
        r"\1<redacted>",
    ),
    (re.compile(r'(WithPassword\(\s*")[^"]+', re.IGNORECASE), r"\1<redacted>"),
]


def normalize_for_match(path: str) -> str:
    """Normalize path separators to '/' so exclusion segments written with
    either '\\' or '/' match on every OS, not just the one the config was
    authored on."""
    return path.replace("\\", "/").lower()


def is_excluded(path: str, excluded_segments) -> bool:
    normalized = normalize_for_match(path)
    for segment in excluded_segments:
        if normalize_for_match(segment) in normalized:
            return True
    return False


def get_relative_knowledge_path(base: str, path: str) -> str:
    """Mirrors the PowerShell original's Get-RelativePathSafe: always returns
    a backslash-joined relative path, regardless of host OS, so the stored
    KnowledgePath format stays identical across machines and across the
    PowerShell/Python implementations."""
    rel = os.path.relpath(path, base)
    return rel.replace("/", "\\").replace(os.sep, "\\")


def redact_secrets(text: str) -> str:
    for pattern, replacement in REDACTION_PATTERNS:
        text = pattern.sub(replacement, text)
    return text


def read_text_file(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()
    return redact_secrets(text)


def get_title(text: str, path: str) -> str:
    heading = HEADING_RE.search(text)
    if heading:
        return heading.group(1).strip()

    class_match = CLASS_RE.search(text)
    if class_match:
        return class_match.group(4).strip()

    return os.path.basename(path)


def get_line_number(text: str, offset: int) -> int:
    if offset <= 0:
        return 1
    length = min(offset, len(text))
    if length <= 0:
        return 1
    return text[:length].count("\n") + 1


def split_into_chunks(text: str, size: int, overlap: int):
    if len(text) == 0:
        return [{"start": 0, "end": 0, "text": ""}]

    chunks = []
    start = 0
    text_len = len(text)

    while start < text_len:
        end = min(start + size, text_len)

        if end < text_len:
            candidate = text.rfind("\n", start, end)
            minimum_break = start + int(size * 0.55)
            if candidate > minimum_break:
                end = candidate + 1

        chunk_text = text[start:end]
        chunks.append({"start": start, "end": end, "text": chunk_text})

        if end >= text_len:
            break

        next_start = end - overlap
        if next_start <= start:
            next_start = end
        start = next_start

    return chunks


def get_tokens(text: str):
    if not text or not text.strip():
        return []

    tokens = []
    for match in TOKEN_RE.finditer(text.lower()):
        token = match.group(0).strip("._-")
        if len(token) < 2:
            continue
        if token in STOP_WORDS:
            continue
        tokens.append(token)
    return tokens


def discover_files(config, excluded_segments):
    discovered = []

    for spec in config.get("sources", []):
        spec_root = spec.get("root", "")
        alias = spec.get("alias", "")
        kind = spec.get("kind", "")
        extensions = {ext.lower() for ext in spec.get("extensions", [])}

        if not os.path.isdir(spec_root):
            print(f"WARNING: Source root not found, skipping: {spec_root}", file=sys.stderr)
            continue

        for dirpath, _dirnames, filenames in os.walk(spec_root):
            for filename in filenames:
                _root, ext = os.path.splitext(filename)
                if ext.lower() not in extensions:
                    continue
                full_path = os.path.join(dirpath, filename)
                if is_excluded(full_path, excluded_segments):
                    continue
                relative = get_relative_knowledge_path(spec_root, full_path)
                discovered.append(
                    {
                        "full_name": full_path,
                        "kind": kind,
                        "knowledge_path": f"{alias}\\{relative}",
                    }
                )

    # Deduplicate by full_name (first occurrence wins), then sort by full_name.
    seen = {}
    for entry in discovered:
        seen.setdefault(entry["full_name"], entry)
    return sorted(seen.values(), key=lambda e: e["full_name"])


def build_index(index_dir: str, sources_config: str, chunk_size: int, overlap: int):
    if not os.path.isfile(sources_config):
        raise SystemExit(f"Sources config not found: {sources_config}")

    # utf-8-sig transparently strips a leading UTF-8 BOM if present (e.g. a
    # config hand-edited with Notepad on Windows) and is a no-op otherwise.
    with open(sources_config, "r", encoding="utf-8-sig") as f:
        config = json.load(f)

    os.makedirs(index_dir, exist_ok=True)

    excluded_segments = config.get("excludedSegments", DEFAULT_EXCLUDED_SEGMENTS)

    if not config.get("sources"):
        raise SystemExit(f"Sources config '{sources_config}' does not define any 'sources' entries.")

    files = discover_files(config, excluded_segments)

    chunks = []
    file_records = []
    chunk_number = 0

    for file in files:
        content = read_text_file(file["full_name"])
        relative_path = file["knowledge_path"]
        with open(file["full_name"], "rb") as fh:
            sha256 = hashlib.sha256(fh.read()).hexdigest()
        title = get_title(content, file["full_name"])
        split = split_into_chunks(content, chunk_size, overlap)

        file_records.append(
            {
                "path": relative_path,
                "kind": file["kind"],
                "sha256": sha256,
                "bytes": os.path.getsize(file["full_name"]),
                "chunks": len(split),
            }
        )

        for part in split:
            chunk_number += 1
            start_line = get_line_number(content, part["start"])
            end_line = get_line_number(content, part["end"])

            chunks.append(
                {
                    "id": f"chunk-{chunk_number:06d}",
                    "kind": file["kind"],
                    "path": relative_path,
                    "title": title,
                    "startLine": start_line,
                    "endLine": end_line,
                    "sha256": sha256,
                    "text": part["text"],
                }
            )

    term_frequencies_by_chunk = {}
    document_frequency = {}
    lexical_index = {}

    for chunk in chunks:
        tokens = get_tokens(chunk["text"])
        tf = {}
        seen = set()

        for token in tokens:
            tf[token] = tf.get(token, 0) + 1
            if token not in seen:
                document_frequency[token] = document_frequency.get(token, 0) + 1
                seen.add(token)

        for token in seen:
            lexical_index.setdefault(token, []).append(chunk["id"])

        term_frequencies_by_chunk[chunk["id"]] = tf

    chunk_count = len(chunks)
    vectors = []
    term_stats = {}

    for chunk in chunks:
        tf = term_frequencies_by_chunk[chunk["id"]]
        token_total = sum(tf.values())

        weights = {}
        sum_squares = 0.0

        if token_total > 0:
            for term, count in tf.items():
                df = document_frequency[term]
                idf = math.log((1.0 + chunk_count) / (1.0 + df)) + 1.0
                weight = (count / token_total) * idf
                weights[term] = weight
                sum_squares += weight * weight

        top_terms = []
        compact_weights = {}
        sorted_weights = sorted(weights.items(), key=lambda kv: kv[1], reverse=True)[:80]
        for term, value in sorted_weights:
            if not term or not term.strip():
                continue
            rounded_weight = round(value, 6)
            top_terms.append({"term": term, "weight": rounded_weight})
            compact_weights[term] = rounded_weight

        vectors.append(
            {
                "id": chunk["id"],
                "norm": round(math.sqrt(sum_squares), 6),
                "weights": compact_weights,
            }
        )

        term_stats[chunk["id"]] = {"tokenCount": token_total, "topTerms": top_terms}

    manifest = {
        "generatedAtUtc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z",
        "generatedBy": "ai-orchestration/bin/update-vector-db.py",
        "sourcesConfig": os.path.abspath(sources_config),
        "chunkSize": chunk_size,
        "overlap": overlap,
        "indexedFiles": len(files),
        "indexedChunks": chunk_count,
        "indexKind": "local sparse TF-IDF vectors plus lexical inverted index",
        "sources": file_records,
    }

    chunks_path = os.path.join(index_dir, "chunks.jsonl")
    vectors_path = os.path.join(index_dir, "sparse-vectors.jsonl")
    lexical_path = os.path.join(index_dir, "lexical-index.json")
    term_stats_path = os.path.join(index_dir, "term-stats.json")
    manifest_path = os.path.join(index_dir, "manifest.json")

    with open(chunks_path, "w", encoding="utf-8", newline="\n") as f:
        for chunk in chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    with open(vectors_path, "w", encoding="utf-8", newline="\n") as f:
        for vector in vectors:
            f.write(json.dumps(vector, ensure_ascii=False) + "\n")

    lexical_rows = [
        {"term": term, "chunks": lexical_index[term]} for term in sorted(lexical_index.keys())
    ]
    term_stats_rows = [
        {
            "id": chunk_id,
            "tokenCount": term_stats[chunk_id]["tokenCount"],
            "topTerms": term_stats[chunk_id]["topTerms"],
        }
        for chunk_id in sorted(term_stats.keys())
    ]

    with open(lexical_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(lexical_rows, f, ensure_ascii=False, indent=2)
    with open(term_stats_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(term_stats_rows, f, ensure_ascii=False, indent=2)
    with open(manifest_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    print("Vector context index updated.")
    print(f"Indexed files : {len(files)}")
    print(f"Indexed chunks: {chunk_count}")
    print(f"Index path    : {index_dir}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index-dir", required=True, help="Directory to write the generated index into.")
    parser.add_argument("--sources-config", required=True, help="Path to the JSON sources config file.")
    parser.add_argument("--chunk-size", type=int, default=2400)
    parser.add_argument("--overlap", type=int, default=300)
    args = parser.parse_args()

    build_index(args.index_dir, args.sources_config, args.chunk_size, args.overlap)


if __name__ == "__main__":
    main()
