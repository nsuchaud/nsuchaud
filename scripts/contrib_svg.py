"""Génère contrib.svg : graphe animé des contributions GitHub des 12 derniers mois.

Usage : python3 scripts/contrib_svg.py [utilisateur] [fichier_sortie]
Données : https://github-contributions-api.jogruber.de (public, sans jeton).
"""
import json
import sys
import urllib.request
from datetime import date

USER = sys.argv[1] if len(sys.argv) > 1 else "nsuchaud"
OUT = sys.argv[2] if len(sys.argv) > 2 else "contrib.svg"
MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin",
        "juil.", "août", "sept.", "oct.", "nov.", "déc."]
COLORS = ["#1b202b", "#5a3524", "#8a4a2e", "#c2643c", "#e07a4f"]

req = urllib.request.Request(
    f"https://github-contributions-api.jogruber.de/v4/{USER}?y=last",
    headers={"User-Agent": "contrib-svg"},
)
data = json.load(urllib.request.urlopen(req, timeout=30))
days = data["contributions"]

total = sum(d["count"] for d in days)
active = [d for d in days if d["count"]]
streak = cur = 0
for d in days:
    cur = cur + 1 if d["count"] else 0
    streak = max(streak, cur)


def short(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {MOIS[d.month - 1]} {d.year}"


last = short(active[-1]["date"]) if active else "–"

CELL, GAP = 11, 3
STEP = CELL + GAP
X0, Y0 = 60, 92
first = date.fromisoformat(days[0]["date"]).isoweekday() % 7  # dimanche = 0

cells, months = [], []
last_month, last_col = None, -10
for i, d in enumerate(days):
    k = i + first
    col, row = divmod(k, 7)
    x, y = X0 + col * STEP, Y0 + row * STEP
    lvl = d["level"]
    delay = col * 0.025 + row * 0.015
    cls = "c a" if lvl else "c"
    tip = f'{d["count"]} contribution{"s" if d["count"] > 1 else ""} · {short(d["date"])}'
    cells.append(
        f'<rect class="{cls}" x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="3" '
        f'fill="{COLORS[lvl]}" style="animation-delay:{delay:.3f}s{";--p:" + f"{delay + 1.2:.2f}s" if lvl else ""}">'
        f"<title>{tip}</title></rect>"
    )
    m = date.fromisoformat(d["date"]).month
    if m != last_month:
        if months and col - last_col < 3:
            months.pop()
        months.append((col, MOIS[m - 1]))
        last_month, last_col = m, col

ncols = (len(days) + first + 6) // 7
W = X0 + ncols * STEP + 40
H = 272

month_txt = "".join(
    f'<text x="{X0 + c * STEP}" y="{Y0 - 8}" class="m">{label}</text>' for c, label in months
)
day_txt = "".join(
    f'<text x="{X0 - 10}" y="{Y0 + r * STEP + 9}" class="m" text-anchor="end">{t}</text>'
    for r, t in [(1, "lun"), (3, "mer"), (5, "ven")]
)
stats = [(str(total), "contributions"), (str(len(active)), "jours actifs"),
         (str(streak), "plus longue série"), (last, "dernière contribution")]
sx = (W - 80) / 4
stat_txt = "".join(
    f'<g class="s" style="animation-delay:{1.2 + i * 0.12:.2f}s">'
    f'<line x1="{40 + i * sx}" y1="{H - 62}" x2="{40 + i * sx}" y2="{H - 26}" stroke="#252b38" stroke-width="2"/>'
    f'<text x="{52 + i * sx}" y="{H - 40}" class="v">{v}</text>'
    f'<text x="{52 + i * sx}" y="{H - 26}" class="m">{lab}</text></g>'
    for i, (v, lab) in enumerate(stats)
)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="-apple-system, Segoe UI, Helvetica, Arial, sans-serif">
  <style>
    .m{{font-family:Menlo,Consolas,monospace;font-size:10px;fill:#8a93a6}}
    .h{{font-family:Menlo,Consolas,monospace;font-size:13px;fill:#8a93a6}}
    .h b,.hb{{fill:#e8eaf0;font-weight:700}}
    .v{{font-size:19px;font-weight:700;fill:#e8eaf0}}
    .c{{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .5s cubic-bezier(.3,1.6,.5,1) forwards}}
    .c.a{{animation:pop .5s cubic-bezier(.3,1.6,.5,1) forwards, glow 2.4s ease-in-out var(--p) infinite}}
    @keyframes pop{{from{{opacity:0;transform:scale(.2)}}to{{opacity:1;transform:scale(1)}}}}
    @keyframes glow{{0%,100%{{filter:drop-shadow(0 0 1px #e07a4f)}}50%{{filter:drop-shadow(0 0 6px #e07a4f)}}}}
    .scan{{animation:scan 6s linear 1.6s infinite;opacity:0}}
    @keyframes scan{{0%{{transform:translateX(0);opacity:0}}5%{{opacity:.5}}90%{{opacity:.5}}100%{{transform:translateX({ncols * STEP}px);opacity:0}}}}
    .s{{opacity:0;animation:fade .6s ease-out forwards}}
    @keyframes fade{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
    .cur{{animation:b 1s steps(1) infinite}}@keyframes b{{50%{{opacity:0}}}}
  </style>
  <defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#6ea8fe" stop-opacity="0"/><stop offset=".5" stop-color="#6ea8fe" stop-opacity=".35"/><stop offset="1" stop-color="#6ea8fe" stop-opacity="0"/></linearGradient></defs>
  <rect width="{W}" height="{H}" rx="16" fill="#0d0f14"/>
  <text x="40" y="40" class="h">$ git log --author=<tspan class="hb">{USER}</tspan> --since="12 mois"<tspan class="cur" fill="#e07a4f"> ▍</tspan></text>
  {month_txt}{day_txt}
  <rect class="scan" x="{X0 - 30}" y="{Y0 - 4}" width="30" height="{7 * STEP + 4}" fill="url(#g)"/>
  {"".join(cells)}
  {stat_txt}
</svg>
'''
with open(OUT, "w", encoding="utf-8") as f:
    f.write(svg)
print(f"{OUT} : {total} contributions, {len(active)} jours actifs")
