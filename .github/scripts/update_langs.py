"""Generate langs.svg with the most used languages across the user's public repos.

Replaces the external github-readme-stats service, which may be unavailable.
Runs inside GitHub Actions and uses the GITHUB_TOKEN environment variable.
"""

import json
import os
import urllib.request
from html import escape
from pathlib import Path

USER = os.environ.get("PROFILE_USER", "Ja0zinh0")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUTPUT = Path("langs.svg")
TOP_N = 8

# Colors from GitHub Linguist (subset); unknown languages fall back to gray.
COLORS = {
    "Python": "#3572A5",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "Java": "#b07219",
    "C#": "#178600",
    "PHP": "#4F5D95",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "SCSS": "#c6538c",
    "Shell": "#89e051",
    "Dockerfile": "#384d54",
    "Dart": "#00B4AB",
    "Go": "#00ADD8",
    "Ruby": "#701516",
    "C": "#555555",
    "C++": "#f34b7d",
    "Kotlin": "#A97BFF",
    "Vue": "#41b883",
    "Angular": "#dd0031",
    "TSQL": "#e38c00",
    "Batchfile": "#C1F12E",
}
FALLBACK_COLOR = "#8b949e"


def gh_get(url: str):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-langs-updater",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def collect_languages() -> dict[str, int]:
    totals: dict[str, int] = {}
    page = 1
    while True:
        repos = gh_get(
            f"https://api.github.com/users/{USER}/repos?type=owner&per_page=100&page={page}"
        )
        if not repos:
            break
        for repo in repos:
            if repo.get("fork") or repo.get("archived"):
                continue
            langs = gh_get(repo["languages_url"])
            for name, size in langs.items():
                totals[name] = totals.get(name, 0) + size
        if len(repos) < 100:
            break
        page += 1
    return totals


def render_svg(totals: dict[str, int]) -> str:
    top = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)[:TOP_N]
    total_bytes = sum(totals.values()) or 1
    row_h = 30
    width = 420
    bar_x = 130
    bar_max = width - bar_x - 60
    height = 52 + row_h * max(len(top), 1)

    rows = []
    for i, (name, size) in enumerate(top):
        pct = size * 100 / total_bytes
        y = 52 + i * row_h
        color = COLORS.get(name, FALLBACK_COLOR)
        bar_w = max(4, bar_max * pct / 100)
        rows.append(
            f'<text x="20" y="{y + 14}" class="lang">{escape(name)}</text>'
            f'<rect x="{bar_x}" y="{y + 4}" width="{bar_max}" height="10" rx="5" class="track"/>'
            f'<rect x="{bar_x}" y="{y + 4}" width="{bar_w:.1f}" height="10" rx="5" fill="{color}"/>'
            f'<text x="{width - 20}" y="{y + 14}" text-anchor="end" class="pct">{pct:.1f}%</text>'
        )

    if not top:
        rows.append('<text x="20" y="70" class="lang">Nenhum dado de linguagem encontrado</text>')

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="Linguagens mais usadas">'
        '<style>'
        '.title{font:600 16px -apple-system,Segoe UI,Ubuntu,sans-serif;fill:#c0caf5}'
        '.lang{font:500 13px -apple-system,Segoe UI,Ubuntu,sans-serif;fill:#a9b1d6}'
        '.pct{font:500 12px -apple-system,Segoe UI,Ubuntu,sans-serif;fill:#c0caf5}'
        '.track{fill:#292e42}'
        '</style>'
        f'<rect width="{width}" height="{height}" rx="10" fill="#1a1b26"/>'
        f'<text x="20" y="30" class="title">Linguagens mais usadas</text>'
        + "".join(rows)
        + "</svg>"
    )


def main() -> None:
    totals = collect_languages()
    OUTPUT.write_text(render_svg(totals), encoding="utf-8")
    top = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)[:TOP_N]
    print("Top languages:", ", ".join(name for name, _ in top) or "none")


if __name__ == "__main__":
    main()
