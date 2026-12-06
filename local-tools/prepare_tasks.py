"""PLE: download every dev task with the kit's own code and list each task's image tag and health check.

Run from ~/ple-work/ple:  uv run python <this file> ~/ple-work/local.env ~/ple-work/tasks-plan.json
Read-only on the tasks; writes only the plan file.
"""
import importlib.util, json, os, pathlib, sys

envfile, out = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location("plerun", "eval/run.py")
run = importlib.util.module_from_spec(spec)
sys.modules["plerun"] = run  # dataclasses in run.py look their module up here
spec.loader.exec_module(run)
values = {**os.environ, **run.check.read_env_file(envfile)}
dev = run.artifacts.load_dev_set(run.artifacts.DEV_SET_FILE)
ids = list(dev)
found = run.resolve_tasks(ids, None, values)
plan = []
for t in ids:
    d = found[t]
    env = d / "environment"
    toml = run.task_toml(d)
    hc = ((toml.get("environment") or {}).get("healthcheck") or {})
    plan.append({
        "task": t,
        "grading": dev[t].grading,
        "dir": str(d),
        "env": str(env),
        "tag": f"plebench-task-{t}:{run.tree_sha256(env)[:20]}",
        "hash": run.tree_sha256(env)[:20],
        "healthcheck": hc.get("command"),
        "docker_image": (toml.get("environment") or {}).get("docker_image"),
    })
pathlib.Path(out).write_text(json.dumps(plan, indent=1))
print(f"{len(plan)} tasks downloaded; {len({p['hash'] for p in plan})} distinct environments; plan -> {out}")
