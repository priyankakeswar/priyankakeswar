import html
import json
import os
import urllib.request
from pathlib import Path

owner = "priyankakeswar"
repos = []
page = 1
while True:
    request = urllib.request.Request(
        f"https://api.github.com/users/{owner}/repos?type=owner&per_page=100&page={page}",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-updater"})
    if os.getenv("GH_TOKEN"):
        request.add_header("Authorization", "Bearer " + os.environ["GH_TOKEN"])
    with urllib.request.urlopen(request, timeout=30) as response:
        batch = json.load(response)
    repos.extend(batch)
    if len(batch) < 100:
        break
    page += 1

def clean(value):
    return html.escape(" ".join(value.split())).replace("|", "&#124;").replace("[", "&#91;").replace("]", "&#93;").replace("*", "&#42;").replace("`", "&#96;")

selected = sorted((r for r in repos if r["owner"]["login"].lower() == owner
    and not r["private"] and not r["fork"] and not r["archived"]
    and r["name"].lower() != owner and "hide-from-profile" not in r.get("topics", [])),
    key=lambda r: r.get("pushed_at") or "", reverse=True)[:8]
rows = ["| Repository | Description | Language | Stars |", "| --- | --- | --- | --- |"]
for r in selected:
    rows.append(f'| [{clean(r["name"])}]({r["html_url"]}) | {clean(r.get("description") or "—")} | {clean(r.get("language") or "—")} | {r["stargazers_count"]} |')
body = "\n".join(rows) if selected else "New projects will appear here automatically."
path = Path("README.md")
old = path.read_text(encoding="utf-8")
start, end = "<!-- PROJECTS:START -->", "<!-- PROJECTS:END -->"
if old.count(start) != 1 or old.count(end) != 1 or old.index(start) > old.index(end):
    raise ValueError("Invalid project markers")
new = old.split(start)[0] + start + "\n\n" + body + "\n\n" + end + old.split(end)[1]
if new != old:
    path.write_text(new, encoding="utf-8")
