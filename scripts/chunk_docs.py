import json
import re
from pathlib import Path
import tiktoken

KB_DIR = Path("knowledge_base")
OUT_PATH = Path("data/chunks.jsonl")
MAX_TOKENS = 350
OVERLAP_TOKENS = 50

enc = tiktoken.get_encoding("cl100k_base")


def count_tokens(text: str) -> int:
    return len(enc.encode(text))


def split_by_headings(md_text: str):
    lines = md_text.splitlines()
    sections = []
    current_heading = "Introduction"
    current_body = []

    for line in lines:
        if re.match(r"^#{1,3}\s+", line):
            if current_body:
                sections.append((current_heading, "\n".join(current_body).strip()))
            current_heading = line.strip("# ").strip()
            current_body = []
        else:
            current_body.append(line)

    if current_body:
        sections.append((current_heading, "\n".join(current_body).strip()))

    return sections


def chunk_section(text: str):
    tokens = enc.encode(text)
    if len(tokens) <= MAX_TOKENS:
        return [text]

    chunks = []
    start = 0
    while start < len(tokens):
        end = min(start + MAX_TOKENS, len(tokens))
        chunks.append(enc.decode(tokens[start:end]))
        if end == len(tokens):
            break
        start = end - OVERLAP_TOKENS

    return chunks


def main():
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    all_chunks = []
    idx = 0

    files = sorted(KB_DIR.glob("*.md"))
    print(f"Found {len(files)} markdown files")

    for f in files:
        doc_id = f.stem
        text = f.read_text(encoding="utf-8")
        for heading, body in split_by_headings(text):
            for piece in chunk_section(body):
                piece = piece.strip()
                if not piece:
                    continue
                all_chunks.append({
                    "chunk_id": f"c{idx:04d}",
                    "doc_id": doc_id,
                    "title": heading,
                    "text": piece,
                    "tokens": count_tokens(piece),
                })
                idx += 1

    with OUT_PATH.open("w", encoding="utf-8") as out:
        for c in all_chunks:
            out.write(json.dumps(c, ensure_ascii=False) + "\n")

    print(f"Wrote {len(all_chunks)} chunks to {OUT_PATH}")


if __name__ == "__main__":
    main()