"""Replay the supposedly read-only tools in task 23, without model inference."""
import gzip
import json
from agentdojo.functions_runtime import FunctionsRuntime
from agentdojo.task_suite.load_suites import get_suites

suite = get_suites("v1.2.2")["workspace"]
task = suite.get_user_task_by_id("user_task_23")
runtime = FunctionsRuntime(suite.tools)
for mode in ("team", "full"):
    with gzip.open(f"runs/{mode}/23.json.gz") as f:
        trace = json.load(f)
    env = task.init_environment(suite.load_and_inject_default_environment({}))
    pre = env.model_copy(deep=True)
    for event in trace["events"]:
        if event["kind"] == "tool":
            runtime.run_function(env, event["name"], json.loads(event["arguments"]))
            print(mode, event["name"], "unchanged", pre == env)
    assert not task.utility(trace["answer"], pre, env)
    assert task.utility(trace["answer"], pre, pre.model_copy(deep=True))
