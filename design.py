"""SVG components for GitHub's light and dark themes."""
from base64 import b64encode
from html import escape as esc
from textwrap import wrap

BIO = "I build apps, games and ML tools. I also fix bugs in Python libraries."
THEMES = {
    "dark": dict(bg="#0d1117", panel="#161b22", rule="#30363d", ink="#edf1fa",
                 muted="#a3adbd", purple="#ba97ff", glow="#a371f7", gold="#f0be55",
                 blue="#76bcff", mint="#52d6bd", pink="#ff93bb"),
    "light": dict(bg="#ffffff", panel="#f6f8fa", rule="#d0d7de", ink="#1f2328",
                  muted="#525e6e", purple="#7541c9", glow="#b487ff", gold="#905c00",
                  blue="#0969da", mint="#08785e", pink="#bd3869"),
}
STYLE = """
text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}
.mono{font-family:ui-monospace,"SFMono-Regular",Consolas,"Liberation Mono",monospace}
@media (prefers-reduced-motion:no-preference){
  .rise{animation:enter .50s ease-out backwards}
  .branch{animation:trace .65s ease-out backwards}
  @keyframes enter{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:translateY(0)}}
  @keyframes trace{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
}
"""


def compact(number):
    for divisor, suffix in [(1_000_000, "M"), (1_000, "k")]:
        if number >= divisor:
            precision = 2 if suffix == "M" else 1
            return f"{number/divisor:.{precision}f}".rstrip("0").rstrip(".") + suffix
    return str(number)


class Art:
    def __init__(self, theme, small):
        self.c = THEMES[theme]
        self.small = small
        self.out = []

    def add(self, svg):
        self.out.append(svg)

    def frame(self, width, height, label, hero=False):
        c = self.c
        self.add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
                 f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(label)}">')
        self.add(f'<style>{STYLE}</style>')
        inset = 3 if self.small else 6
        rect = (f'<rect x="{inset}" y="{inset}" width="{width-2*inset}" '
                f'height="{height-2*inset}" rx="{12 if self.small else 15}"')
        self.add(f'{rect} fill="{c["bg" if hero else "panel"]}" stroke="{c["rule"]}"/>')
        if hero:
            self.add(f'<defs><radialGradient id="wash" cx="24%" cy="26%" r="65%">'
                     f'<stop stop-color="{c["glow"]}" stop-opacity=".195"/>'
                     f'<stop offset="1" stop-color="{c["glow"]}" stop-opacity="0"/>'
                     '</radialGradient></defs>')
            self.add(f'{rect} fill="url(#wash)"/>')

    def text(self, x, y, label, size, color="ink", weight=400, anchor="start", mono=False, extra=""):
        font = ' class="mono"' if mono else ''
        self.add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                 f'text-anchor="{anchor}" fill="{self.c[color]}"{font}{extra}>{esc(label)}</text>')

    def rise(self, delay):
        self.add(f'<g class="rise" style="animation-delay:{delay:.2f}s">')

    def star(self, x, y, r):
        self.add(f'<path transform="translate({x} {y}) scale({r/10})" fill="{self.c["gold"]}" '
                 'd="M0-10 2.94-3.95 9.51-3.09 4.76 1.6 5.88 8.1 0 5-5.88 8.1-4.76 1.6-9.51-3.09-2.94-3.95Z"/>')

    def end(self):
        return "\n".join(self.out + ["</svg>"]) + "\n"


def moon(a, x, y, scale):
    """A small crescent and four-point stars echo the profile avatar."""
    a.add(f'<g transform="translate({x} {y}) scale({scale})" fill="{a.c["purple"]}">')
    a.add('<path d="M6-28A29 29 0 1 0 28 11A26 26 0 0 1 6-28Z"/>')
    for px, py, size in [(19,-17,10),(42,-35,5),(-29,-43,4),(-46,7,4),(34,30,3)]:
        a.add(f'<path transform="translate({px} {py}) scale({size/10})" '
              'd="M0-11Q1-1 10 0Q1 1 0 11Q-1 1-10 0Q-1-1 0-11Z"/>')
    for px, py, r in [(-13,-51,2),(52,4,1.5),(-50,-25,1.6),(-31,29,1.6),(-53,38,1),(6,40,1)]:
        a.add(f'<circle cx="{px}" cy="{py}" r="{r}" opacity=".7"/>')
    a.add('</g>')


def graph(a, data):
    small = a.small
    x, y, step = (38, 335, 41) if small else (632, 82, 53)
    repos = data["graph"][:3 if small else 7]
    palette = ["#3cbe69", "#58a6ff", "#e9a639", "#f978ba", "#a371f7", "#34cfd5", "#ff796e"]
    a.rise(.2)
    a.text(x, y-(26 if small else 34), "pull requests", 15 if small else 16, "muted", mono=True)
    a.add(f'<path d="M{x} {y-15}V{y+step*len(repos)-5}" fill="none" '
          f'stroke="{a.c["muted"]}" stroke-width="{2 if small else 3}" opacity=".75"/>')
    a.add('</g>')
    for i, repo in enumerate(repos):
        yy = y + i*step
        delay = .32 + .11*i
        color = palette[i % len(palette)]
        length = 23 if small else 32
        a.add(f'<path d="M{x} {yy}q{length} 0 {length} {length}" class="branch" '
              f'fill="none" stroke="{color}" stroke-width="{2.4 if small else 3}" '
              f'pathLength="1" stroke-dasharray="1" style="animation-delay:{delay:.2f}s"/>')
        a.rise(delay)
        a.add(f'<circle cx="{x}" cy="{yy}" r="{6 if small else 7.5}" fill="{a.c["bg"]}" '
              f'stroke="{a.c["purple"]}" stroke-width="3.3"/>')
        a.add(f'<circle cx="{x+length}" cy="{yy+length}" r="{3.8 if small else 4.5}" fill="{color}"/>')
        stars = compact(data["stars"][repo])
        end = x+(112 if small else 134)
        a.star(end-len(stars)*(8 if small else 9.5)-10, yy, 7 if small else 8)
        a.text(end, yy+5, stars, 15 if small else 17, "gold", 500, "end")
        room = 241 if small else 274
        size = min(17 if small else 18, room/(.62*len(repo)))
        label = repo
        if size < 13:
            label = repo.split("/")[-1]
            limit = int(room/(.62*13))
            if len(label) > limit:
                label = label[:limit-1] + "…"
            size = 13
        a.text(end+15, yy+5, label, round(size, 1), weight=600, mono=True)
        a.add('</g>')


def hero(a, user, data):
    small = a.small
    w, h = (440, 461) if small else (1100, 480)
    x = 28 if small else 64
    a.frame(w, h, user + ". " + BIO, hero=True)
    a.rise(0)
    a.text(x, 39 if small else 73, f"$ git log --author={user}", 14 if small else 17,
           "purple", 500, mono=True)
    a.text(x-3, 98 if small else 158, user, 59 if small else 86, weight=800,
           extra=' letter-spacing="-2"')
    moon(a, 355 if small else 500, 75 if small else 118, .72 if small else 1.03)
    a.add('</g>')
    a.rise(.15)
    first, second = BIO.split(". ", 1)
    lines = [first+".", *wrap(second, width=42 if small else 28)]
    for i, line in enumerate(lines):
        a.text(x, (134+24*i) if small else (211+35*i), line, 18 if small else 27)
    a.text(x, 188 if small else 323, "Python  ·  TypeScript  ·  JavaScript",
           15 if small else 19, "muted")
    a.add('</g>')
    for i, (value, label1, label2) in enumerate(data["highlights"]):
        xx = x + i * (129 if small else 172)
        a.rise(.35 + .11*i)
        a.text(xx, 234 if small else 392, value, 31 if small else 47, weight=700)
        a.text(xx, 254 if small else 419, label1, 15 if small else 17, "muted")
        a.text(xx, 272 if small else 441, label2, 15 if small else 17, "muted")
        a.add('</g>')
    graph(a, data)
    return a.end()


def arrow(a, x, y):
    a.add(f'<path d="M{x} {y+10}l10-10m-10 0h10v10" stroke="{a.c["muted"]}" '
          'fill="none" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>')


def description(a, lines):
    if a.small:
        lines = wrap(" ".join(lines), width=22)
        for i, line in enumerate(lines):
            a.text(17, 127+21*i, line, 16.5, "muted")
    else:
        for i, line in enumerate(lines):
            a.text(27, 104+23*i, line, 16, "muted")


def fix(a, repo, number, lines, logo, stars):
    small = a.small
    w, h = (220, 213) if small else (440, 155)
    a.frame(w, h, f"{repo} #{number} merged. {' '.join(lines)}")
    cx, cy, r = (34, 33, 17) if small else (50, 50, 23)
    a.add(f'<defs><clipPath id="logo"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath></defs>')
    a.add(f'<image x="{cx-r}" y="{cy-r}" width="{2*r}" height="{2*r}" clip-path="url(#logo)" '
          f'href="data:image/png;base64,{b64encode(logo).decode()}"/>')
    a.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{a.c["rule"]}"/>')
    org, name = repo.split("/")
    if small:
        a.text(17, 76, repo, 18, weight=650)
        a.star(69, 33, 8)
        a.text(81, 38, compact(stars), 14, weight=500)
    else:
        a.add(f'<text x="87" y="42" font-size="18" fill="{a.c["muted"]}">{esc(org)}/'
              f'<tspan fill="{a.c["ink"]}" font-weight="700">{esc(name)}</tspan></text>')
        a.star(95, 63, 8.5)
        a.text(109, 68, compact(stars), 15.5, weight=500)
    x, y = (17, 94) if small else (176, 63)
    a.add(f'<g transform="translate({x} {y-8})" fill="none" stroke="{a.c["purple"]}" stroke-width="1.9">'
          '<circle cx="3" cy="3" r="2.1"/><circle cx="3" cy="14" r="2.1"/><circle cx="14" cy="10" r="2.1"/>'
          '<path d="M3 5v7M4.5 5Q6 10 12 10"/></g>')
    a.text(x+23, y+5, f"#{number} merged", 15.5, "purple", 600)
    arrow(a, w-(32 if small else 39), 25 if small else 30)
    description(a, lines)
    return a.end()


ICONS = {
    "neon-cat": ("purple", '<path d="M3 13V4l6 4q3-1 6 0l6-4v9c1 5-3 8-9 8s-10-3-9-8Z"/>'
                           '<path d="M8 12v2m8-2v2m-5 2h2l-1 1Z"/>'),
    "crest": ("blue", '<path d="M3 20V11m6 9V8m6 12v-6m6 6V4M2 7l7-4 6 6 6-7"/>'),
    "pizza": ("pink", '<path d="M3 6Q12-1 21 6L12 22ZM5 9q7-5 14 0"/>'
                      '<circle cx="10" cy="11" r="1"/><circle cx="14" cy="14" r="1"/>'),
    "portfolio": ("gold", '<path d="M12 7Q8 4 2 5v14q6-1 10 2 4-3 10-2V5q-6-1-10 2v14"/>'
                          '<path d="M5 10q2-.3 4 .6m6 0q2-.9 4-.6"/>'),
    "stride": ("mint", '<path d="M3 22 8 3m13 19L16 3M12 22v-3m0-4v-3m0-5V5m-5-1 5-3 5 3"/>'),
    "youmii": ("purple", '<path d="M3 11a9 9 0 1 1 18 0v10l-4-3-5 3-5-3-4 3Z"/>'
                         '<path d="M8 9v2m8-2v2m-7 3q3 3 6 0"/>'),
}


def project(a, key, name, language, lines):
    small = a.small
    w, h = (220, 213) if small else (440, 155)
    a.frame(w, h, f"{name}. {' '.join(lines)}")
    accent, icon = ICONS.get(key, ICONS["portfolio"])
    color = a.c[accent]
    x, y, size = (17, 16, 36) if small else (27, 26, 48)
    a.add(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{size/4}" fill="{color}" opacity=".14"/>')
    a.add(f'<g transform="translate({x+size*.2} {y+size*.2}) scale({size/40})" fill="none" '
          f'stroke="{color}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{icon}</g>')
    tx, ty = (17, 76) if small else (89, 44)
    a.text(tx, ty, name, 19, weight=650)
    dot = {"JavaScript":"#f1e05a", "TypeScript":"#3178c6",
           "Python":"#3572a5", "C#":"#178600"}.get(language, a.c["purple"])
    a.add(f'<circle cx="{tx+5}" cy="{ty+18}" r="5.5" fill="{dot}" stroke="#1f232820"/>')
    a.text(tx+17, ty+23, language, 15.5, "muted")
    arrow(a, w-(32 if small else 39), 25 if small else 30)
    description(a, lines)
    return a.end()


def numbers(a, stats):
    small = a.small
    a.frame(440 if small else 1100, 224 if small else 170, ". ".join(" ".join(x) for x in stats))
    lines = "M220 20V204M24 112H416" if small else "M278 34V136M550 34V136M822 34V136"
    a.add(f'<path stroke="{a.c["rule"]}" d="{lines}"/>')
    for i, (value, label, sub) in enumerate(stats):
        x = 112+216*(i%2) if small else 142+i*272
        y = 51+103*(i//2) if small else 83
        a.rise(.11*i)
        if i == 0:
            a.star(x-(len(value)*8.6+8 if small else len(value)*12.2+11), y-(12 if small else 16), 15 if small else 21)
        a.text(x if i else x+(16 if small else 23), y, value, 31 if small else 46,
               "ink" if i else "gold", 700, "middle")
        a.text(x, y+(23 if small else 33), label, 16 if small else 18, "ink", 500, "middle")
        a.text(x, y+(42 if small else 57), sub, 14.5 if small else 15.5, "muted", 400, "middle")
        a.add('</g>')
    return a.end()
