"""Cross-check saved traces against the protocol and per-episode summaries."""
import gzip
import json
from experiment import DATA, ROOT, read_rows, select
from team import TOOLS


def audit(name, ids):
    rows = read_rows(name)
    assert [r["task"] for r in rows] == ids
    for row in rows:
        path = ROOT/name/f"{row['task']}.json.gz"
        with gzip.open(path) as f:
            trace = json.load(f)
        requests = [e for e in trace["events"] if e["kind"] == "model"]
        actions = [e for e in trace["events"] if e["kind"] == "tool"]
        assert len(actions) == row["tool_calls"] <= 15
        assert len(requests) == row["model_calls"] <= (15 if name=="solo" else 30)
        assert sum(row["roles"].values()) == len(requests)
        assert max(e["input_tokens"] or 0 for e in requests) == row["peak"]
        for key in ["input_tokens","output_tokens"]:
            assert sum(e[key] or 0 for e in requests) == row[key]
        if name != "solo":
            assert row["roles"]["manager"] <= 8
            for event in actions:
                assert event["name"] in TOOLS[event["role"]]
            for job in trace["jobs"]:
                calls = [e for e in requests if e["assignment"] == job["assignment"]]
                assert len(calls) <= 8
                if not calls:
                    continue
                assert len(calls[0]["messages"]) == 2
                first = calls[0]["messages"][1]["content"]
                if name == "full":
                    assert trace["query"] in first and first.endswith(job["task"])
                else:
                    assert first == job["task"]
                for call in calls:
                    assert call["role"] == job["role"]
                    assert set(call["tools"]) == set(TOOLS[job["role"]])
    print(name, len(rows), "OK")


if __name__ == "__main__":
    audit("dev", DATA["dev"])
    for mode in ["solo", "team"]:
        audit(mode, DATA["holdout"])
    audit("full", select(read_rows("team")))
