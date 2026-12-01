import hashlib
import io
import json
import subprocess
from html import escape
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
PLAN = json.loads((ROOT / "data/pbe-reviewed-captures.json").read_text())

def sha(data):
    return hashlib.sha256(data).hexdigest()

def retrieve(item):
    repo = "Parsa-Emami/" + item["repo"]
    meta = json.loads(subprocess.check_output(["gh", "api", f"repos/{repo}/actions/runs/{item['run_id']}"]))
    if meta["head_sha"] != item["head"] or meta["conclusion"] != "success":
        raise ValueError("Unaccepted capture run")
    raw = subprocess.check_output(["gh", "api", f"repos/{repo}/actions/artifacts/{item['artifact_id']}/zip"])
    if sha(raw) != item["zip_sha256"]:
        raise ValueError("Artifact bytes differ from reviewed archive")
    with ZipFile(io.BytesIO(raw)) as archive:
        if archive.namelist().count(item["file"]) != 1:
            raise ValueError("Missing or duplicate approved capture")
        capture = archive.read(item["file"])
    if sha(capture) != item["sha256"]:
        raise ValueError("Capture bytes differ from reviewed image")
    if not capture.startswith(b"\x89PNG\r\n\x1a\n") and not capture.startswith(b"\xff\xd8\xff"):
        raise ValueError("Unsupported image bytes")
    return capture

def main():
    assets = {item["file"]: retrieve(item) for item in PLAN}
    target = ROOT / "docs/product-evidence"
    target.mkdir(parents=True, exist_ok=True)
    lines = ["# Reviewed product evidence", "", "Actual reviewed workflow captures; local synthetic data except the Attestara public viewer. No independent or production acceptance is implied.", ""]
    for item in PLAN:
        (target / item["file"]).write_bytes(assets[item["file"]])
        lines.extend([f"## {item['name']}", "", f"![{item['caption']}]({item['file']})", "",
                      f"{item['caption']} [Source run](https://github.com/Parsa-Emami/{item['repo']}/actions/runs/{item['run_id']})",
                      f"Source SHA: `{item['head']}` · image SHA-256: `{item['sha256']}`", ""])
    (target / "README.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
