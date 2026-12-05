#!/usr/bin/env python3
"""For the comment of evals.yml: of each scenario with some FALLA, each turn's calls (name and the start of
their input and of their result) and the start of each response, in a folded block. So whoever reads the pull request
(or Claude, which cannot download the artifact) sees why it failed without the whole transcript.

Usage: python3 tests/evals/failure_summary.py <results folder>
"""
import json, pathlib, sys

out = pathlib.Path(sys.argv[1])
try:
    res = json.loads((out / "resultados.json").read_text(encoding="utf-8"))
except (OSError, ValueError):
    sys.exit(0)
for r in res:
    name = r.get("escenario") or r.get("nombre") or ""
    if all(c.get("ok") for c in r.get("comprobaciones", [])):
        continue
    t = out / f"{name}.md"
    if not t.is_file():
        continue
    lines = []
    for block in t.read_text(encoding="utf-8").split("\n### "):
        head, _, body = block.partition("\n")
        body = body.strip().replace("```", "ˋˋˋ")
        lines.append(f"### {head}\n{body[:600]}\n")
    text = "\n".join(lines)[:12000]
    print(f"<details><summary>{name}: calls and responses</summary>\n\n````\n{text}\n````\n</details>\n")
