#!/usr/bin/env python3
"""AGNI_OS stats generator. Writes assets/graph.svg, stats.svg, streak.svg (red arcade theme)."""
import os, json, random, datetime as dt, urllib.request

USER = os.environ.get("GH_USER", "Ballsy-Brit")
TOKEN = os.environ.get("GH_TOKEN", "")
OUT = "assets"
RED = ["#161B22", "#5C1317", "#9B1C22", "#D32F2F", "#FF5252"]
F = "font-family=\"'Courier New',Courier,monospace\" font-weight=\"bold\""

def gql(q, v=None):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": v or {}}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json", "User-Agent": "agni-stats"})
    with urllib.request.urlopen(req, timeout=60) as r:
        d = json.load(r)
    if d.get("errors"):
        raise SystemExit(json.dumps(d["errors"]))
    return d["data"]

QU = """query($u:String!){user(login:$u){createdAt followers{totalCount}
repositories(ownerAffiliations:OWNER,isFork:false,first:100){totalCount nodes{stargazerCount}}}}"""
QY = """query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){contributionsCollection(from:$f,to:$t){
totalCommitContributions totalIssueContributions totalPullRequestContributions totalPullRequestReviewContributions
contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""

def fetch():
    u = gql(QU, {"u": USER})["user"]
    now = dt.datetime.utcnow()
    created = int(u["createdAt"][:4])
    days, tot = {}, dict(commits=0, prs=0, reviews=0, issues=0)
    for y in range(created, now.year + 1):
        to = now.strftime("%Y-%m-%dT%H:%M:%SZ") if y == now.year else f"{y}-12-31T23:59:59Z"
        c = gql(QY, {"u": USER, "f": f"{y}-01-01T00:00:00Z", "t": to})["user"]["contributionsCollection"]
        tot["commits"] += c["totalCommitContributions"]; tot["prs"] += c["totalPullRequestContributions"]
        tot["reviews"] += c["totalPullRequestReviewContributions"]; tot["issues"] += c["totalIssueContributions"]
        for w in c["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                days[d["date"]] = d["contributionCount"]
    repos = u["repositories"]
    tot.update(stars=sum(n["stargazerCount"] for n in repos["nodes"]), repos=repos["totalCount"],
               followers=u["followers"]["totalCount"])
    return days, tot

def D(s): return dt.date.fromisoformat(s)
def fmt(d): return d.strftime("%b %d, %Y").replace(" 0", " ")
def n(x): return f"{x:,}"

def frame(w, h, title, right=""):
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" shape-rendering="crispEdges">',
         f'<rect width="{w}" height="{h}" fill="#0D1117"/><rect x="2" y="2" width="{w-4}" height="{h-4}" fill="none" stroke="#30363D" stroke-width="4"/>']
    for x, y in [(0, 0), (w-8, 0), (0, h-8), (w-8, h-8)]:
        s.append(f'<rect x="{x}" y="{y}" width="8" height="8" fill="#F85149"/>')
    s.append(f'<text x="24" y="38" {F} font-size="18" fill="#F85149">{title}</text>')
    if right: s.append(f'<text x="{w-24}" y="38" text-anchor="end" {F} font-size="12" fill="#8B949E">{right}</text>')
    return s

def graph(days, today):
    W, H, L, T, P, C = 900, 230, 44, 72, 15, 12
    start = today - dt.timedelta(days=(today.weekday() + 1) % 7) - dt.timedelta(weeks=52)
    cells = []
    for col in range(53):
        for row in range(7):
            d = start + dt.timedelta(days=col * 7 + row)
            if d <= today: cells.append((col, row, d, days.get(d.isoformat(), 0)))
    mx = max([c[3] for c in cells] + [1])
    total = sum(c[3] for c in cells)
    def lvl(c): return 0 if c == 0 else 1 if c <= mx*.25 else 2 if c <= mx*.5 else 3 if c <= mx*.75 else 4
    s = frame(W, H, "CONTRIBUTION_LOG.DAT", f"{n(total)} CONTRIBUTIONS IN THE LAST YEAR")
    s.append(f'<clipPath id="g"><rect x="{L}" y="{T}" width="{53*P}" height="{7*P}"/></clipPath>')
    last = -1
    for col in range(53):
        d = start + dt.timedelta(days=col * 7)
        if d.month != last and d <= today and (col == 0 or d.day <= 7):
            s.append(f'<text x="{L+col*P}" y="{T-8}" {F} font-size="11" fill="#8B949E">{d.strftime("%b").upper()}</text>'); last = d.month
    for r, t in [(1, "MON"), (3, "WED"), (5, "FRI")]:
        s.append(f'<text x="12" y="{T+r*P+10}" {F} font-size="9" fill="#8B949E">{t}</text>')
    random.seed(5)
    for col, row, d, c in cells:
        x, y, l = L + col*P, T + row*P, lvl(c)
        s.append(f'<rect x="{x}" y="{y}" width="{C}" height="{C}" fill="{RED[l]}"><title>{d.isoformat()}: {c}</title></rect>')
        if l == 4:
            s.append(f'<rect x="{x}" y="{y}" width="{C}" height="{C}" fill="#FFB4B4" opacity="0"><animate attributeName="opacity" values="0;0.55;0" dur="2.6s" begin="-{random.uniform(0,2.6):.1f}s" repeatCount="indefinite"/></rect>')
    s.append(f'<g clip-path="url(#g)"><rect x="{L}" y="{T}" width="14" height="{7*P}" fill="#FF5252" opacity="0.28"><animate attributeName="x" values="{L-20};{L+53*P}" dur="6s" repeatCount="indefinite"/></rect></g>')
    ly = H - 30; lx = W - 24 - 190
    s.append(f'<text x="{lx}" y="{ly+10}" {F} font-size="11" fill="#8B949E">LESS</text>')
    for i in range(5): s.append(f'<rect x="{lx+44+i*18}" y="{ly}" width="12" height="12" fill="{RED[i]}"/>')
    s.append(f'<text x="{lx+142}" y="{ly+10}" {F} font-size="11" fill="#8B949E">MORE</text>')
    s.append(f'<text x="24" y="{ly+10}" {F} font-size="11" fill="#8B949E">SYNCED {today.isoformat()}</text></svg>')
    return "\n".join(s)

def sprite(rows, pal, px, ox, oy):
    o = []
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".": o.append(f'<rect x="{ox+x*px}" y="{oy+y*px}" width="{px}" height="{px}" fill="{pal[ch]}"/>')
    return "".join(o)

FA = ["....r....", "...rr....", "...rrr.r.", "..rrrrrr.", ".rrrooorr", ".rrooooor", "rrroyyoor", "rrroyyoor", "rrrooooor", ".rrrooorr", "..rrrrrr.", "...rrrr.."]
FB = ["......r..", "...rrr...", "..rrrr.r.", "..rrrrrr.", ".rrrooorr", ".rrooooor", "rrroyyoor", "rrroyyoor", "rrrooooor", ".rrrooorr", "..rrrrrr.", "...rrrr.."]
FP = {"r": "#D32F2F", "o": "#FF7043", "y": "#FFD54F"}

def streaks(days, today):
    ds = sorted(D(k) for k, v in days.items() if v > 0)
    best = (0, None, None); run = 0; prev = None; rs = None
    for d in ds:
        if prev and (d - prev).days == 1: run += 1
        else: run, rs = 1, d
        if run > best[0]: best = (run, rs, d)
        prev = d
    d = today if days.get(today.isoformat(), 0) > 0 else today - dt.timedelta(days=1)
    cur = 0; cs = d
    while days.get(d.isoformat(), 0) > 0: cur += 1; cs = d; d -= dt.timedelta(days=1)
    return cur, cs, best

def streak(days, today):
    W, H = 900, 210
    cur, cs, (bl, bs, be) = streaks(days, today)
    total = sum(days.values()); first = min(D(k) for k in days)
    s = frame(W, H, "STREAK.DAT", "KEEP THE FLAME ALIVE")
    cols = [(150, n(total), "TOTAL CONTRIBUTIONS", f"{fmt(first)} - PRESENT", "#E6EDF3"),
            (450, str(cur), "CURRENT STREAK", f"{fmt(cs)} - {fmt(today)}" if cur else "START A NEW ONE", "#FF5252"),
            (750, str(bl), "LONGEST STREAK", f"{fmt(bs)} - {fmt(be)}" if bs else "-", "#E6EDF3")]
    for x, v, lab, sub, col in cols:
        s.append(f'<text x="{x}" y="132" text-anchor="middle" {F} font-size="44" fill="{col}">{v}</text>')
        s.append(f'<text x="{x}" y="158" text-anchor="middle" {F} font-size="13" fill="#F85149">{lab}</text>')
        s.append(f'<text x="{x}" y="180" text-anchor="middle" {F} font-size="11" fill="#8B949E">{sub}</text>')
    for x in (300, 600):
        for y in range(62, 180, 12): s.append(f'<rect x="{x}" y="{y}" width="4" height="6" fill="#30363D"/>')
    a, b = sprite(FA, FP, 3, 436, 50), sprite(FB, FP, 3, 436, 50)
    s.append(f'<g><animate attributeName="opacity" values="1;0" keyTimes="0;0.5" dur="0.5s" calcMode="discrete" repeatCount="indefinite"/>{a}</g>')
    s.append(f'<g><animate attributeName="opacity" values="0;1" keyTimes="0;0.5" dur="0.5s" calcMode="discrete" repeatCount="indefinite"/>{b}</g></svg>')
    return "\n".join(s)

def stats(t, days):
    W, H = 900, 250
    s = frame(W, H, "PLAYER_STATS.EXE", "LIVE FROM GITHUB")
    items = [("TOTAL CONTRIBS", sum(days.values())), ("COMMITS", t["commits"]), ("PULL REQUESTS", t["prs"]), ("CODE REVIEWS", t["reviews"]),
             ("ISSUES", t["issues"]), ("STARS EARNED", t["stars"]), ("REPOSITORIES", t["repos"]), ("FOLLOWERS", t["followers"])]
    for i, (lab, v) in enumerate(items):
        x, y = 22 + (i % 4) * 217, 62 + (i // 4) * 90
        s.append(f'<rect x="{x}" y="{y}" width="205" height="78" fill="#161B22" stroke="#30363D" stroke-width="2"/><rect x="{x}" y="{y}" width="6" height="78" fill="#F85149"/>')
        s.append(f'<text x="{x+22}" y="{y+30}" {F} font-size="11" fill="#8B949E">{lab}</text>')
        s.append(f'<text x="{x+22}" y="{y+62}" {F} font-size="30" fill="#E6EDF3">{n(v)}</text>')
    return "\n".join(s) + "</svg>"

def write(name, txt):
    os.makedirs(OUT, exist_ok=True)
    open(f"{OUT}/{name}", "w").write(txt)

if __name__ == "__main__":
    days, tot = fetch()
    today = dt.datetime.utcnow().date()
    write("graph.svg", graph(days, today)); write("streak.svg", streak(days, today)); write("stats.svg", stats(tot, days))
    print("done", len(days), "days")
