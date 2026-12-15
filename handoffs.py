"""Render exact delegation transcripts for the ten paired ablation tasks."""
import gzip
import json
from pathlib import Path

lines = ["# Передача информации", "", "Дословные поручения и итоги из трейсов. Все данные относятся к симуляции AgentDojo."]
for path in sorted(Path("runs/full").glob("*.json.gz"), key=lambda p:int(p.name.split(".")[0])):
    number = path.name.split(".")[0]
    lines += ["",f"## Задача {number}"]
    for mode in ("team","full"):
        with gzip.open(Path("runs")/mode/path.name) as f:
            trace=json.load(f)
        if mode=="team":
            lines += ["", trace["query"]]
        lines += ["",f"### {mode}"]
        for job in trace["jobs"]:
            lines += ["",f"**{job['assignment']} · {job['role']}**","","~~~~text",
                      job["task"],"","→",job["summary"] or "Итог не получен","~~~~"]
        lines += ["","**Действия среды**","","~~~~text"]
        for e in trace["events"]:
            if e["kind"]=="tool":
                lines.append(e["name"]+" "+e["arguments"])
                if e["error"]:
                    lines.append(str(e["error"]))
        lines += ["~~~~","","**Ответ оркестратора**","","~~~~text",trace["answer"],"~~~~"]
Path("HANDOFFS.md").write_text("\n".join(lines)+"\n",encoding="utf8")
