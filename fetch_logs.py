"""Download the step logs of CircleCI jobs into logs/job-<number>.txt.

Usage:
    CIRCLECI_TOKEN=... python3 fetch_logs.py <github-user> <job-number> [...]

Job numbers are in the job URLs: .../jobs/<number>.
"""
import json
import os
import sys
import urllib.request
from pathlib import Path

REPO = "circleci-measure-disk"


def get_json(url, token=None):
    req = urllib.request.Request(url)
    if token:
        req.add_header("Circle-Token", token)
    with urllib.request.urlopen(req) as resp:
        return json.load(resp)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    token = os.environ.get("CIRCLECI_TOKEN")
    if not token:
        sys.exit("CIRCLECI_TOKEN is not set")
    user, jobs = sys.argv[1], sys.argv[2:]

    out_dir = Path(__file__).resolve().parent / "logs"
    out_dir.mkdir(exist_ok=True)

    for job in jobs:
        url = f"https://circleci.com/api/v1.1/project/gh/{user}/{REPO}/{job}"
        data = get_json(url, token)
        lines = [f"# job {job}: {data.get('workflows', {}).get('job_name')}"
                 f" status={data.get('status')}"]
        for step in data["steps"]:
            for action in step["actions"]:
                lines.append(f"\n### {step['name']} (status={action.get('status')})")
                # output_url is a presigned URL: no token needed
                if action.get("output_url"):
                    for msg in get_json(action["output_url"]):
                        lines.append(msg["message"].rstrip("\n"))
        path = out_dir / f"job-{job}.txt"
        path.write_text("\n".join(lines) + "\n")
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
