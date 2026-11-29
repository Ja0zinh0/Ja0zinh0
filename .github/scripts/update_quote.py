"""Update the Random Dev Quote section in README.md using programming-quotes-api."""

import json
import random
import re
import urllib.request
from pathlib import Path

QUOTES_URL = (
    "https://raw.githubusercontent.com/mudroljub/programming-quotes-api/master/data/quotes.json"
)
README_PATH = Path("README.md")
START_MARKER = "<!--START_SECTION:quote-->"
END_MARKER = "<!--END_SECTION:quote-->"

FALLBACK_QUOTES = [
    {
        "text": "Programs must be written for people to read, and only incidentally for machines to execute.",
        "author": "Harold Abelson",
    },
    {
        "text": "Talk is cheap. Show me the code.",
        "author": "Linus Torvalds",
    },
    {
        "text": "Simplicity is prerequisite for reliability.",
        "author": "Edsger W. Dijkstra",
    },
]


def fetch_quotes() -> list[dict[str, str]]:
    """Fetch programming quotes from mudroljub/programming-quotes-api with a local fallback."""
    req = urllib.request.Request(
        QUOTES_URL,
        headers={"User-Agent": "github-actions-quote-updater"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        valid = [
            {
                "text": " ".join(item["text"].split()),
                "author": " ".join(item["author"].split()),
            }
            for item in data
            if isinstance(item, dict) and item.get("text") and item.get("author")
        ]
        return valid or FALLBACK_QUOTES
    except Exception as exc:
        print(f"Warning: failed to fetch external quotes ({exc}); using fallback list.")
        return FALLBACK_QUOTES


def update_readme_quote(readme_path: Path = README_PATH) -> tuple[str, str]:
    """Replace the quote block inside README.md and return the selected (text, author)."""
    content = readme_path.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"({re.escape(START_MARKER)})(.*?)({re.escape(END_MARKER)})",
        re.DOTALL,
    )
    match = pattern.search(content)
    if not match:
        raise RuntimeError(
            f"Markers {START_MARKER} and {END_MARKER} not found in {readme_path}."
        )

    current_block = match.group(2)
    quotes = fetch_quotes()
    candidates = [q for q in quotes if q["text"] not in current_block] or quotes
    chosen = random.choice(candidates)

    quote_text = chosen["text"].strip().strip('"').strip("“”")
    author = chosen["author"]
    formatted = f'\n"{quote_text}"\n\n— {author}\n'

    updated = pattern.sub(lambda m: f"{m.group(1)}{formatted}{m.group(3)}", content, count=1)
    readme_path.write_text(updated, encoding="utf-8")
    return quote_text, author


if __name__ == "__main__":
    quote_text, author = update_readme_quote()
    print(f'Updated quote: "{quote_text}" — {author}')
