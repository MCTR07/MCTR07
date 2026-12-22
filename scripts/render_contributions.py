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
    last30 = sum(n for day,n in days if day > end-timedelta(days=30))
    # Each date occupies one tile. The four vertices share a single projection.
    spans = max((day-first_sunday).days//7 for day,_ in days)+1
    def column_height(n):
        return 2.5 if not n else 8+102*math.sqrt(n/peak)
    # Maximize the projection's tilt while reserving headroom for a peak
    # anywhere on the calendar, even when the oldest week is the busiest.
    for tilt100 in range(305, 99, -5):
        tilt=tilt100/100
        origin_y=max(185, max(171+column_height(n)-w*tilt-r*10.2
                    for day,n in days for w,r in [divmod((day-first_sunday).days,7)]))
        if origin_y+(spans+.25)*tilt+7.85*10.2+16<=460:
            break
    else:
        raise ValueError("Calendar projection would exceed its frame")
    origin = (128, origin_y)
    vx, vy = (19.2, tilt), (-12.1, 10.2)
    def point(w, r, z=0):
        return (origin[0]+w*vx[0]+r*vy[0], origin[1]+w*vx[1]+r*vy[1]-z)
    def polygon(points, fill, **attrs):
        coordinates=" ".join(f"{x:.2f},{y:.2f}" for x,y in points)
        extra=" ".join(f'{k.replace("_","-")}="{v}"' for k,v in attrs.items())
        return f'<polygon points="{coordinates}" fill="{fill}" {extra}/>'
    plate=[point(-.3,-.3,-4),point(spans+.25,-.3,-4),point(spans+.25,7.3,-4),point(-.3,7.3,-4)]
    # Inactive days remain quiet; intensity and height reflect actual daily counts.
    parts=[f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="520" viewBox="0 0 1200 520" role="img" aria-labelledby="title desc">
<title id="title">{escape(title)}</title>
<desc id="desc">MCTR07 GitHub calendar, {escape(period)}. {active} active days, {peak} peak contributions, {last30} contributions in the last 30 days. Square-root scaled columns; no fabricated activity.</desc>
<defs>
<linearGradient id="frame" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#1c2025"/><stop offset=".6" stop-color="#0c0e10"/><stop offset="1" stop-color="#040506"/></linearGradient>
<linearGradient id="metal" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#ebeff2"/><stop offset=".47" stop-color="#9ca6af"/><stop offset="1" stop-color="#565c65"/></linearGradient>
<linearGradient id="red" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#ff6054"/><stop offset="1" stop-color="#8b181f"/></linearGradient>
<linearGradient id="hot" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#ff9b52"/><stop offset=".42" stop-color="#ff4a13"/><stop offset="1" stop-color="#b22116"/></linearGradient>
<linearGradient id="plate" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#1d2228"/><stop offset="1" stop-color="#090b0f"/></linearGradient>
<radialGradient id="stage"><stop stop-color="#24282c" stop-opacity=".64"/><stop offset="1" stop-color="#050607" stop-opacity="0"/></radialGradient>
<style>text{{font-family:Arial,Helvetica,sans-serif}} .mono{{font-family:ui-monospace,Consolas,monospace}}
.rise{{transform-box:fill-box;transform-origin:bottom;animation:rise 1.35s cubic-bezier(.2,.82,.2,1) both}}
@keyframes rise{{0%{{transform:scaleY(.08)}}65%{{transform:scaleY(1.045)}}100%{{transform:scaleY(1)}}}}
@media(prefers-reduced-motion:reduce){{.rise{{animation:none!important}}}}</style>
</defs>
<rect x="1" y="1" width="1198" height="518" rx="17" fill="#050607" stroke="#30353a" stroke-width="2"/>
<rect x="9" y="9" width="1182" height="502" rx="11" fill="url(#frame)" stroke="#1f2328"/>
<ellipse cx="670" cy="324" rx="538" ry="177" fill="url(#stage)"/>
<text x="36" y="37" fill="#9da5ad" font-size="13" font-weight="600" letter-spacing="1.1">MCTR07 / ACTIVITY</text>
<text x="36" y="105" fill="#f5f7f8" font-size="65" font-weight="700" letter-spacing="-3">{total:,}</text>
<text x="36" y="130" fill="#d0d5d9" font-size="17">Contributions in the last year</text>
<text x="37" y="151" fill="#929ba4" font-size="12" class="mono">{escape(period)}</text>
<path d="M570 33V134 M766 33V134 M962 33V134" stroke="#33373c"/>
<text x="595" y="44" font-size="12" fill="#9ea7af" letter-spacing=".6">ACTIVE DAYS</text><text x="595" y="84" font-size="35" fill="#f3f5f6" font-weight="700">{active}</text>
<text x="791" y="44" font-size="12" fill="#9ea7af" letter-spacing=".6">BEST DAY</text><text x="791" y="84" font-size="35" fill="#ff7541" font-weight="700">{peak}</text>
<text x="987" y="44" font-size="12" fill="#9ea7af" letter-spacing=".6">LAST 30 DAYS</text><text x="987" y="84" font-size="35" fill="#f3f5f6" font-weight="700">{last30}</text>
<path d="M595 111H740 M791 111H936 M987 111H1158" stroke="#353940"/>
<path d="M36 165H1164" stroke="#30343a"/>
"""]
    # A slim dark base, precisely aligned to the calendar projection.
    parts.append(polygon([(x,y+12) for x,y in plate], "#000000",opacity=".55"))
    parts.append(polygon([plate[3],plate[2],(plate[2][0],plate[2][1]+7),(plate[3][0],plate[3][1]+7)],"#15181c",stroke="#353a40",stroke_width=".8"))
    parts.append(polygon([plate[1],plate[2],(plate[2][0],plate[2][1]+7),(plate[1][0],plate[1][1]+7)],"#090b0d",stroke="#30343a",stroke_width=".8"))
    parts.append(polygon(plate,"url(#plate)",stroke="#454c53",stroke_width=".8"))
    cells=[]
    for day,n in days:
        week,row=divmod((day-first_sunday).days,7)
        cells.append((week,row,day,n))
    # Painter's ordering: back-to-front. Render complete solids, not floating bars.
    for week,row,day,n in sorted(cells,key=lambda c:point(c[0],c[1])[1]):
        height=column_height(n)
        a,b,c,d=(point(week+.10,row+.10,height),point(week+.89,row+.10,height),
                 point(week+.89,row+.89,height),point(week+.10,row+.89,height))
        base_b=(b[0],b[1]+height)
        base_c=(c[0],c[1]+height)
        base_d=(d[0],d[1]+height)
        if not n:
            top,front,side,edge="#22262b","#14171a","#101215","#343a41"
        elif n==peak:
            top,front,side,edge="#ffb16b","url(#hot)","#8b241b","#ffc58c"
        elif n/peak>=.38:
            top,front,side,edge="#ff6a55","url(#red)","#76202a","#ff8a77"
        else:
            top,front,side,edge="#dce2e8","url(#metal)","#454c55","#ebeff2"
        attrs=f' class="rise" style="animation-delay:{min(week*.014,.72):.3f}s"' if n else ""
        parts.append(f'<g{attrs}><title>{day}: {n} contribution{"s" if n!=1 else ""}</title>')
        parts.append(polygon([d,c,base_c,base_d],front,stroke=edge,stroke_width=".32" if n else ".48"))
        parts.append(polygon([b,c,base_c,base_b],side,stroke=edge,stroke_width=".32" if n else ".48"))
        parts.append(polygon([a,b,c,d],top,stroke=edge,stroke_width=".6"))
        if n:
            parts.append(f'<path d="M{d[0]:.2f} {d[1]:.2f} L{c[0]:.2f} {c[1]:.2f}" stroke="{edge}" stroke-width="1.5" stroke-opacity=".95"/>')
        parts.append("</g>")
    # Label each full month at the outer edge; the graph stays a true one-date-per-tile calendar.
    for week,row,day,n in cells:
        if day.day==1:
            x,y=point(week+.4,7.6,-4)
            parts.append(f'<text x="{x:.1f}" y="{y+12:.1f}" fill="#a7afb6" font-size="12" text-anchor="middle" class="mono">{day:%b}</text>')
    parts.append("""<path d="M36 462H1164" stroke="#30353a"/>
<text x="36" y="488" fill="#d0d4d9" font-size="13">GitHub calendar</text>
<text x="36" y="505" fill="#9099a2" font-size="11">Daily refresh • API-visible contributions • square-root height scale</text>
<g transform="translate(788 476)"><text x="0" y="12" fill="#a3aab2" font-size="11">No activity</text><rect x="68" y="2" width="16" height="13" rx="2.5" fill="#252a30" stroke="#404650"/>
<rect x="89" y="2" width="16" height="13" rx="2.5" fill="#c8d0d7"/><rect x="110" y="2" width="16" height="13" rx="2.5" fill="#ff6054"/><rect x="131" y="2" width="16" height="13" rx="2.5" fill="#ff9048"/>
<text x="154" y="12" font-size="11" fill="#a3aab2">Peak</text></g>
<circle cx="1156" cy="489" r="3.5" fill="#ff7541"/>
</svg>""")
    svg="\n".join(parts)+"\n"
    ET.fromstring(svg)
    return svg

if __name__ == "__main__":
    source, destination = map(Path, sys.argv[1:])
    svg = render(json.loads(source.read_text()))
    temp = destination.with_suffix(".tmp")
    temp.write_text(svg)
    temp.replace(destination)
