import json
import os
import urllib.request
from collections import Counter
from html import escape
from pathlib import Path


def get_public_json(url):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-metrics"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as response:
        return json.load(response)


username = os.environ["GITHUB_REPOSITORY_OWNER"]
user = get_public_json(f"https://api.github.com/users/{username}")
repos = []
page = 1
while True:
    batch = get_public_json(f"https://api.github.com/users/{username}/repos?type=owner&per_page=100&page={page}")
    repos.extend(repo for repo in batch if not repo["private"])
    if len(batch) < 100:
        break
    page += 1

metrics = [("Repositories", user["public_repos"]), ("Followers", user["followers"]),
           ("Stars", sum(r["stargazers_count"] for r in repos)),
           ("Forks", sum(r["forks_count"] for r in repos))]
languages = Counter(r["language"] for r in repos if r["language"]).most_common(4)
colors = ["#A78BFA", "#5EEAD4", "#60A5FA", "#F9A8D4"]
parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="300" viewBox="0 0 800 300">',
         '<defs><linearGradient id="edge"><stop stop-color="#A78BFA"/><stop offset="1" stop-color="#5EEAD4"/></linearGradient></defs>',
         '<rect width="800" height="300" rx="18" fill="#0D1117"/>',
         '<rect x="1" y="1" width="798" height="298" rx="17" fill="none" stroke="url(#edge)" stroke-opacity=".65"/>',
         '<g font-family="Segoe UI,Arial,sans-serif" fill="#E6EDF3">',
         '<text x="28" y="37" font-size="19" font-weight="700">GitHub overview</text>']
for i, (label, value) in enumerate(metrics):
    x = 28 + i * 190
    parts.extend([f'<rect x="{x}" y="55" width="175" height="76" rx="10" fill="#161B26"/>',
                  f'<text x="{x+14}" y="79" fill="#AAB5C5" font-size="13">{label}</text>',
                  f'<text x="{x+14}" y="112" fill="{colors[i]}" font-size="27" font-weight="700">{value}</text>'])
parts.append('<text x="28" y="164" font-size="16" font-weight="700">Public repositories by primary language</text>')
for i, (language, count) in enumerate(languages):
    y = 184 + i * 26
    width = int(490 * count / max(1, len(repos)))
    parts.extend([f'<text x="28" y="{y+12}" font-size="13" fill="#C9D1D9">{escape(language)}</text>',
                  f'<rect x="180" y="{y+2}" width="490" height="12" rx="6" fill="#212938"/>',
                  f'<rect x="180" y="{y+2}" width="{max(4,width)}" height="12" rx="6" fill="{colors[i]}"/>',
                  f'<text x="688" y="{y+12}" font-size="13" fill="#C9D1D9">{count} repos</text>'])
parts.append('</g></svg>')
Path("profile-metrics.svg").write_text("".join(parts), encoding="utf-8")
