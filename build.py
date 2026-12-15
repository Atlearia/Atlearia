"""Build the profile with Python 3.10+ and the public GitHub API."""
import json
import os
from collections import Counter
from pathlib import Path
from urllib.parse import urlencode, quote
from urllib.request import Request, urlopen
from xml.etree import ElementTree

import design

ROOT = Path(__file__).resolve().parent
USER = "Atlearia"
GITHUB = "https://github.com/"
SITE = "https://ningye.ca/"
GAME = "https://atlearia.github.io/McGill-Physics-Hackathon-2026/"

# Curated descriptions stay human-written. The builder verifies each PR's status.
FIXES = [
    ("home-assistant/core", 197951,
     ("Bang & Olufsen speakers now finish setup", "even when Beolink is turned off.")),
    ("sqlfluff/sqlfluff", 9464,
     ("A new command generates expected YAML", "for Jinja tests from the SQL files.")),
    ("fonttools/fonttools", 4529,
     ("A filter now keeps variable components", "even in glyphs without outlines.")),
    ("fonttools/fonttools", 4517,
     ("Font authors now get a warning when a", "layout table drops feature variations.")),
]
PROJECTS = [
    ("neon-cat", "The Neon Cat", "JavaScript", "McGill-Physics-Hackathon-2026",
     ("Use heat, cold and gravity to solve seven", "physics puzzles in your browser.")),
    ("crest", "Crest", "TypeScript", "mpchacks",
     ("Explore company spending in 3D and ask", "questions about individual expenses.")),
    ("pizza", "Pizza Lunch Rush", "JavaScript", "mckinsey-ai-hackathon",
     ("Run a school pizza counter and practice", "math with a bilingual coach.")),
    ("portfolio", "Portfolio", "JavaScript", "Website",
     ("A 3D portfolio set in a candlelit study,", "with an open book on the desk.")),
    ("stride", "Stride Ahead", "Python", "AGEEI",
     ("Computer vision research for detecting", "and describing outdoor hazards.")),
    ("youmii", "Youmii", "C#", "Youmii",
     ("An animated desktop companion with", "local AI chat, memory and mini-games.")),
]


def github(endpoint):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": USER + "-profile"}
    if token := os.getenv("GH_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request("https://api.github.com/" + endpoint, headers=headers), timeout=30) as res:
        return json.load(res)


def public_prs(get=github):
    """Request only public PRs and reject incomplete search results."""
    records = {}
    for page in range(1, 11):
        params = urlencode(dict(q=f"is:pr is:public author:{USER}", per_page=100, page=page,
                                sort="created", order="asc"))
        batch = get("search/issues?" + params)
        if batch["incomplete_results"]:
            raise RuntimeError("Incomplete GitHub search. Keep the previous cards.")
        for item in batch["items"]:
            repo = item["repository_url"].removeprefix("https://api.github.com/repos/")
            if item["user"]["login"].casefold() != USER.casefold() or repo.count("/") != 1:
                raise ValueError("Unexpected search result")
            records[(repo, item["number"])] = bool(item["pull_request"]["merged_at"])
        if len(records) == batch["total_count"]:
            return records
    raise RuntimeError("GitHub's search window did not cover every PR.")


def summarize(prs, get=github):
    hackathons = json.loads((ROOT / "hackathons.json").read_text(encoding="utf-8"))
    stars = {}
    for repo in sorted({repo for repo, _ in prs}):
        info = get("repos/" + repo)
        if info["visibility"] != "public" or info["full_name"].casefold() != repo.casefold():
            raise ValueError("Cannot verify a public repository")
        stars[repo] = info["stargazers_count"]
    external = {name for name in stars if name.split("/")[0].casefold() != USER.casefold()}
    merged = Counter(repo for (repo, _), done in prs.items() if done and repo in external)
    return {
        "stars": stars,
        "graph": sorted(external, key=lambda name: (-stars[name], name))[:7],
        "highlights": [
            (str(sum(merged.values())), "PRs merged", "upstream"),
            (str(len(merged)), "upstream", "repositories"),
            (design.compact(sum(stars[name] for name in merged)), "combined stars", "across them"),
        ],
        "stats": [
            (str(sum(len(event["awards"]) for event in hackathons)), "hackathon awards"),
            (str(len(hackathons)), "hackathons"),
            (str(len(prs)), "PRs opened"),
            (str(sum(prs.values())), "PRs merged"),
        ],
    }


def build(prs, data):
    for repo, number, _ in FIXES:
        if not prs.get((repo, number)):
            raise ValueError(f"Cannot verify merged PR {repo}#{number}")
    files = {}

    def card(key, url, alt, renderer, *args, width="100%"):
        for theme in ("light", "dark"):
            for small in (False, True):
                svg = renderer(design.Art(theme, small), *args)
                ElementTree.fromstring(svg)
                suffix = "-small" if small else ""
                files[f"assets/{key}{suffix}-{theme}.svg"] = svg
        return (f'<a href="{design.esc(url)}"><picture>'
                f'<source media="(max-width: 980px) and (prefers-color-scheme: dark)" srcset="assets/{key}-small-dark.svg">'
                f'<source media="(max-width: 980px)" srcset="assets/{key}-small-light.svg">'
                f'<source media="(prefers-color-scheme: dark)" srcset="assets/{key}-dark.svg">'
                f'<img src="assets/{key}-light.svg" width="{width}" alt="{design.esc(alt)}">'
                '</picture></a>')

    def grid(cards):
        return '<p align="center">\n' + '\n'.join(
            ''.join(cards[i:i+2]) for i in range(0, len(cards), 2)
        ) + '\n</p>'

    def links(items):
        return '<p align="center">' + ' · '.join(
            f'<a href="{design.esc(url)}">{design.esc(title).replace(" ", "&nbsp;")}</a>'
            for title, url in items
        ) + '</p>'

    pulls = GITHUB + "search?type=pullrequests&q=" + quote(f"is:pr author:{USER} is:public")
    merged = pulls + quote(f" is:merged -user:{USER}")
    hero = card("hero", pulls, f"{USER}. {design.BIO} Public pull requests.",
                design.hero, USER, data)
    stats = card("stats", pulls, ". ".join(" ".join(entry) for entry in data["stats"]),
                 design.numbers, data["stats"])
    fixes = []
    for repo, number, lines in FIXES:
        org = repo.split("/")[0]
        logo = (ROOT / "assets" / "logos" / f"{org}.png").read_bytes()
        fixes.append(card(f"merged/{org}-{number}", f"{GITHUB}{repo}/pull/{number}",
                          f"{repo} #{number} merged. {' '.join(lines)}", design.fix,
                          repo, number, lines, logo, data["stars"][repo], width="49%"))
    projects = [
        card(f"built/{key}", f"{GITHUB}{USER}/{repo}", f"{name}. {' '.join(lines)}",
             design.project, key, name, lang, lines, width="49%")
        for key, name, lang, repo, lines in PROJECTS
    ]
    sections = [
        hero,
        links([("Portfolio", SITE), ("Repos", f"{GITHUB}{USER}?tab=repositories&type=source"),
               ("All PRs", pulls), ("Upstream PRs", merged)]),
        "### Built", grid(projects),
        links([("The Neon Cat", GAME), ("Crest", "https://mpchacks.vercel.app/"),
               ("Pizza Lunch Rush", "https://mckinsey-ai-hackathon.vercel.app/")]),
        '<p align="center"><a href="PROJECTS.md">Explore all projects →</a></p>',
        "### By the numbers", stats,
        "### Merged upstream", grid(fixes),
    ]
    files["README.md"] = "\n\n".join(sections) + "\n"
    return files


if __name__ == "__main__":
    prs = public_prs()
    output = build(prs, summarize(prs))
    for path, content in output.items():
        dest = ROOT / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8", newline="\n")
    print(f"Generated {len(output)} files from {len(prs)} public pull requests.")
