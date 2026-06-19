#!/usr/bin/env python3
"""MemoForge v3 drift-check (MF3-2).

Varre memory/*.md, compara o `source_hash` do frontmatter com um sha256 fresco
do arquivo em `source`. Reporta divergencia. Stdlib apenas.

Uso:
    python tools/drift_check.py [memory_dir]
Saida: 0 = sem drift, 1 = drift/erros encontrados.
"""
import hashlib
import sys
from pathlib import Path


def parse_frontmatter(text):
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    meta = {}
    for line in text[3:end].strip("\n").splitlines():
        if ":" in line:
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    mem_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "memory")
    if not mem_dir.is_dir():
        print(f"[ERRO] dir nao encontrado: {mem_dir}")
        return 1

    drift, missing, ok, skipped = [], [], 0, 0
    for md in sorted(mem_dir.glob("*.md")):
        meta = parse_frontmatter(md.read_text(encoding="utf-8", errors="replace"))
        src, expected = meta.get("source"), meta.get("source_hash")
        if not src or not expected:
            skipped += 1
            continue
        if src.startswith(("http://", "https://")):
            skipped += 1  # fontes remotas: fora do escopo offline
            continue
        src_path = Path(src) if Path(src).is_absolute() else (mem_dir / src)
        if not src_path.exists():
            missing.append((md.name, src))
            continue
        actual = sha256_file(src_path)
        if actual != expected:
            drift.append((md.name, src, expected[:12], actual[:12]))
        else:
            ok += 1

    print(f"OK: {ok} | drift: {len(drift)} | fonte ausente: {len(missing)} | sem provenance: {skipped}")
    for name, src, exp, act in drift:
        print(f"  [DRIFT] {name}: {src} mudou (esperado {exp}.., atual {act}..)")
    for name, src in missing:
        print(f"  [FONTE AUSENTE] {name}: {src}")
    return 1 if (drift or missing) else 0


if __name__ == "__main__":
    sys.exit(main())
