"""Build the static Pages demo with traceable deployment metadata."""

import html
import json
import os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    commit = os.getenv("GITHUB_SHA", "local")
    repository = os.getenv("GITHUB_REPOSITORY", "sevendreamzone1/sample-ci-cd")
    built_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    repository_url = f"https://github.com/{repository}"
    replacements = {
        "COMMIT": commit,
        "BUILD_TIME": built_at,
        "REPOSITORY_URL": repository_url,
        "COMMIT_URL": f"{repository_url}/commit/{commit}",
    }
    page = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    for key, value in replacements.items():
        page = page.replace(f"@@{key}@@", html.escape(value, quote=True))
    if "@@" in page:
        raise ValueError("Unresolved template placeholder")
    destination = ROOT / "dist"
    destination.mkdir(exist_ok=True)
    (destination / "index.html").write_text(page, encoding="utf-8")
    (destination / "version.json").write_text(
        json.dumps({"commit": commit, "repository": repository, "built_at": built_at}) + "\n",
        encoding="utf-8",
    )
    print(f"Built site in {destination}")


if __name__ == "__main__":
    main()
