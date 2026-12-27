"""Build a small, light SVG from the public primary language of each owned repository."""
from collections import Counter
from html import escape
import json
from pathlib import Path
from urllib.request import Request, urlopen


def languages():
    tally = Counter()
    for page in range(1, 101):
        url = f"https://api.github.com/users/grammerpro/repos?type=owner&per_page=100&page={page}"
        with urlopen(Request(url, headers={"User-Agent": "grammerpro-profile"}), timeout=20) as res:
            repos = json.load(res)
        for repo in repos:
            if not repo["private"] and repo["owner"]["login"] == "grammerpro":
                tally[repo["language"] or "Unclassified"] += 1
        if len(repos) < 100:
            break
    if not tally:
        raise ValueError("Refusing to replace the chart with an empty response")
    return tally


def chart(tally):
    total = sum(tally.values())
    pairs = sorted(tally.items(), key=lambda row: (row[0] == "Unclassified", -row[1], row[0]))
    if len(pairs) > 6:
        pairs = pairs[:5] + [("Other", sum(count for _, count in pairs[5:]))]
    colors = ["#1974be", "#fa6936", "#008779", "#8265c4", "#d39b16", "#a1b4c6"]
    label = ", ".join(f"{escape(name)} {count}" for name, count in pairs)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 174" width="880" height="174" role="img"><title>{total} public repositories by primary language. {label}</title>',
             '<rect width="880" height="174" rx="16" fill="#f5f8fc"/>',
             '<g font-family="Arial, sans-serif" fill="#102744" font-size="20">',
             f'<text x="26" y="39" font-size="23" font-weight="bold">{total} public repositories</text>',
             '<text x="854" y="38" text-anchor="end" fill="#46607b">By primary language</text>']
    x = 26
    for n, (name, count) in enumerate(pairs):
        width = (828 - 5 * (len(pairs)-1)) * count / total
        dx, dy = 28 + (n % 3)*279, 107 + (n//3)*37
        color = colors[n]
        parts.extend([f'<rect x="{x:.2f}" y="57" width="{width:.2f}" height="13" rx="5" fill="{color}"/>',
                      f'<circle cx="{dx+6}" cy="{dy-7}" r="6" fill="{color}"/>',
                      f'<text x="{dx+23}" y="{dy}">{escape(name)}</text>',
                      f'<text x="{dx+225}" y="{dy}" text-anchor="end" font-weight="bold">{count}</text>'])
        x += width + 5
    parts.append('</g></svg>')
    return '\n'.join(parts) + '\n'


if __name__ == "__main__":
    (Path(__file__).resolve().parents[1] / 'assets/languages.svg').write_text(chart(languages()), encoding="utf-8")
