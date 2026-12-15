"""Re-register portable experiment artifacts under the current absolute path."""
import json
from pathlib import Path
import mlflow

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("LR6")
for folder in sorted(Path("runs").glob("*")):
    meta_path = folder/"metadata.json"
    if not meta_path.exists():
        continue
    meta = json.loads(meta_path.read_text())
    if meta["status"] != "completed":
        continue
    config = json.loads((folder/"config.json").read_text())
    tags = dict(lab="LR6", series=folder.name, commit=meta["commit"], model=config["model"],
                source_run=meta.get("source_run",meta["run_id"]))
    with mlflow.start_run(run_name=folder.name, tags=tags) as run:
        mlflow.log_params(config)
        mlflow.log_metrics(json.loads((folder/"metrics.json").read_text()))
        mlflow.log_artifacts(str(folder))
        meta.update(source_run=tags["source_run"], run_id=run.info.run_id)
        meta_path.write_text(json.dumps(meta,indent=2))
