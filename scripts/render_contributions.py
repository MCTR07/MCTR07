"""Render GitHub's contribution calendar as the profile's isometric SVG."""
from datetime import date, timedelta
import json
import math
from pathlib import Path
import sys
from xml.sax.saxutils import escape
import xml.etree.ElementTree as ET

def render(payload):
    if payload.get("errors"):
        raise ValueError("GitHub returned GraphQL errors; preserving the last good graph")
    user = payload["data"]["user"]
    if user["login"].lower() != "mctr07":
        raise ValueError("Unexpected account")
    calendar = user["contributionsCollection"]["contributionCalendar"]
    days = [(date.fromisoformat(day["date"]), day["contributionCount"])
            for week in calendar["weeks"] for day in week["contributionDays"]]
    if not days or len(days) > 368:
        raise ValueError("Unexpected calendar length")
    if any(type(n) is not int or n < 0 for _, n in days):
        raise ValueError("Invalid contribution count")
    if any(b[0] - a[0] != timedelta(days=1) for a, b in zip(days, days[1:])):
        raise ValueError("Missing, duplicate or out-of-order calendar dates")
    total = sum(n for _, n in days)
    if total != calendar["totalContributions"]:
        raise ValueError("Calendar total does not match daily counts")
    start, end = days[0][0], days[-1][0]
    if len(days) < 360:
        raise ValueError("Expected a full rolling year")
    first_sunday = start - timedelta(days=(start.weekday()+1)%7)
    active = sum(n > 0 for _, n in days)
    peak = max(n for _, n in days)
    title = f"{total:,} contributions in the last year"
    period = f"{start:%d %b %Y} – {end:%d %b %Y}"
    parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="359" viewBox="0 0 960 359" role="img" aria-labelledby="title desc">
<title id="title">{escape(title)}</title><desc id="desc">MCTR07's rolling GitHub contribution calendar, {escape(period)}. {active} active days. Maximum {peak} contributions on one day.</desc>
<defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#17181c"/><stop offset="1" stop-color="#0d0e10"/></linearGradient>
<style>text{{font-family:system-ui,Segoe UI,Arial,sans-serif}} .mono{{font-family:monospace}}.pop{{transform-box:fill-box;transform-origin:bottom;animation:pop .85s cubic-bezier(.16,1,.3,1) both}}@keyframes pop{{from{{transform:scaleY(.12)}}to{{transform:scaleY(1)}}}}@media(prefers-reduced-motion:reduce){{.pop{{animation:none!important}}}}</style></defs>
<rect x="1" y="1" width="958" height="357" rx="18" fill="url(#bg)" stroke="#393a40" stroke-width="2"/>
<text x="29" y="34" font-size="13" fill="#ff6963" letter-spacing="2" class="mono">GITHUB CONTRIBUTION TERRAIN</text>
<text x="29" y="72" font-size="30" font-weight="730" fill="#f4f4f5">{escape(title)}</text>
<text x="930" y="35" font-size="12" fill="#aeb0b8" text-anchor="end" class="mono">{escape(period.upper())}</text>
<text x="930" y="65" font-size="12" fill="#aeb0b8" text-anchor="end">{active} active days · peak {peak}</text>''']
    # Paint from back to front; each date's column rises to a logarithmically scaled height.
    cells=[]
    for day,n in days:
        idx=(day-first_sunday).days
        week,row=divmod(idx,7)
        x,y=93+15.2*week-7.1*row,141+2.1*week+8.5*row
        h=2 if n==0 else 8+52*math.log1p(n)/math.log1p(peak)
        cells.append((x,y,h,n,day,week))
    for x,y,h,n,day,week in sorted(cells,key=lambda c:c[1]):
        top,left,right=("#25272d","#1b1c20","#131417") if not n else (
            ("#ffb29a","#c93b29","#801b19") if n==peak else
            ("#ff7457","#a92e2b","#632023") if n>=3 else
            ("#d5524b","#7e272a","#4b1e23"))
        t=y-h
        css=f' class="pop" style="animation-delay:{min(week*.009,.5):.3f}s"' if n else ""
        parts.append(f'<g{css}><title>{day}: {n} contribution{"s" if n!=1 else ""}</title><g stroke="#34363d" stroke-width=".65" stroke-linejoin="round"><path d="M{x-7:.1f} {t+3.5:.1f}l7 3.5v{h:.1f}l-7 -3.5Z" fill="{left}"/><path d="M{x:.1f} {t+7:.1f}l7 -3.5v{h:.1f}l-7 3.5Z" fill="{right}"/><path d="M{x:.1f} {t:.1f}l7 3.5 -7 3.5 -7 -3.5Z" fill="{top}"/></g></g>')
    parts.append('''<text x="29" y="333" font-size="11" fill="#9b9ca2" class="mono">GITHUB CALENDAR · DAILY REFRESH · ACTUAL CONTRIBUTIONS</text>
<g transform="translate(750 320)"><text x="0" y="12" font-size="10" fill="#aaa">LESS</text><rect x="33" y="2" width="12" height="12" rx="2" fill="#25272d"/><rect x="48" y="2" width="12" height="12" rx="2" fill="#d5524b"/><rect x="63" y="2" width="12" height="12" rx="2" fill="#ff7457"/><rect x="78" y="2" width="12" height="12" rx="2" fill="#ffb29a"/><text x="96" y="12" font-size="10" fill="#aaa">MORE</text></g></svg>''')
    svg="\n".join(parts)+"\n"
    ET.fromstring(svg)
    return svg

if __name__ == "__main__":
    source, destination = map(Path, sys.argv[1:])
    svg = render(json.loads(source.read_text()))
    temp = destination.with_suffix(".tmp")
    temp.write_text(svg)
    temp.replace(destination)
