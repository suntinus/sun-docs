#!/usr/bin/env python3
"""MemoForge v3 backfill de source_hash (MF3-2).

Para cada memory/*.md com `source` local, calcula sha256 e grava em `source_hash`.
Idempotente. Por padrao faz dry-run; use --write para gravar.

Uso:
    python tools/backfill_hashes.py [memory_dir] [--write]
"""
import hashlib
import sys
from pathlib import Path


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def split_frontmatter(text):
    if not text.startswith("---"):
        return None, text
    end = text.find("\n---", 3)
    if end == -1:
        return None, text
    return text[3:end].strip("\n"), text[end + 4:]


def get_field(fm, key):
    for line in fm.splitlines():
        if line.startswith(key + ":"):
            return line.split(":", 1)[1].strip().strip('"').strip("'")
    return None


def set_field(fm, key, value):
    lines = fm.splitlines()
    for i, line in enumerate(lines):
        if line.startswith(key + ":"):
            lines[i] = f"{key}: {value}"
            return "\n".join(lines)
    lines.append(f"{key}: {value}")
    return "\n".join(lines)


def main():
    write = "--write" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--write"]
    mem_dir = Path(args[0] if args else "memory")
    if not mem_dir.is_dir():
        print(f"[ERRO] dir nao encontrado: {mem_dir}")
        return 1

    updated, skipped, missing = 0, 0, 0
    for md in sorted(mem_dir.glob("*.md")):
        text = md.read_text(encoding="utf-8", errors="replace")
        fm, body = split_frontmatter(text)
        if fm is None:
            skipped += 1
            continue
        src = get_field(fm, "source")
        if not src or src.startswith(("http://", "https://")):
            skipped += 1
            continue
        src_path = Path(src) if Path(src).is_absolute() else (mem_dir / src)
        if not src_path.exists():
            print(f"  [FONTE AUSENTE] {md.name}: {src}")
            missing += 1
            continue
        digest = sha256_file(src_path)
        if get_field(fm, "source_hash") == digest:
            skipped += 1
            continue
        new_text = f"---\n{set_field(fm, 'source_hash', digest)}\n---{body}"
        if write:
            md.write_text(new_text, encoding="utf-8")
        print(f"  [{'GRAVADO' if write else 'DRY'}] {md.name}: source_hash={digest[:12]}..")
        updated += 1

    mode = "WRITE" if write else "DRY-RUN (use --write para gravar)"
    print(f"{mode} | atualizados: {updated} | pulados: {skipped} | fonte ausente: {missing}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
