"""예약 시각이 지난 편의 상세 페이지를 공개하고 메인·사이트맵을 갱신합니다.
_upcoming/<dir>/<slug>.html → <dir>/<slug>.html 로 옮기고 (dir 기본값 japan),
index.html 의 <!--HERO--> / <!--SECTIONS--> 구간과 series/*.html, sitemap.xml 을 다시 만듭니다.
메뉴는 지역(일본·한국·아시아·유럽·미주·오세아니아·아프리카·특별편)으로 고정돼 있고, 새 편은 자기 칸에 들어갑니다. 넣는 법은 README.md 참고."""
import json, math, os, shutil, datetime as dt, re, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
eps = json.load(open("tools/episodes.json"))
now = dt.datetime.now(dt.timezone.utc)
e_ = html.escape

# 메뉴 = 지역. 순서대로 상단 버튼이 되고, 공개된 곳이 없어도 칸은 항상 보여요.
LEAD = "릴스로 1분 만에 먼저 보고, 여기서 가는 법·코스·맛집·숙소까지 확인하세요."
GROUPS = {
  "japan": dict(nav="일본", icon="🇯🇵", h1="1분이면 떠나는<br>일본 여행", lead="홋카이도부터 오키나와까지, 지역별로 나눠 지도에 모았어요.", tile="assets/img/covers/hakodate.jpg"),
  "korea": dict(nav="한국", icon="🇰🇷", h1="1분이면 떠나는<br>한국 여행", lead="지금 가기 좋은 국내 여행지와 축제를 지도와 함께 정리해요."),
  "asia": dict(nav="아시아", icon="🌏", h1="1분이면 떠나는<br>아시아 여행", lead="일본과 한국을 뺀 아시아 여행지를 하나씩 채워가요.", maps=["asia"]),
  "europe": dict(nav="유럽", icon="🏰", h1="1분이면 떠나는<br>유럽 여행", lead="유럽 여행지를 하나씩 채워가요.", maps=["europe"]),
  "america": dict(nav="미주", icon="🗽", h1="1분이면 떠나는<br>미주 여행", lead="북미와 중남미 여행지를 하나씩 채워가요.", maps=["na", "latam"]),
  "oceania": dict(nav="오세아니아", icon="🦘", h1="1분이면 떠나는<br>오세아니아 여행", lead="호주와 뉴질랜드, 태평양 섬을 하나씩 채워가요.", maps=["oceania"]),
  "africa": dict(nav="아프리카", icon="🦒", h1="1분이면 떠나는<br>아프리카 여행", lead="아프리카 여행지를 하나씩 채워가요.", maps=["africa"]),
  "special": dict(nav="특별편", icon="🎠", h1="어릴 적 꿈꾸던 그곳,<br>실제로 가볼까요?", lead="AI로 그린 꿈의 장소와, 실제로 갈 수 있는 곳을 이어드려요.", tile=""),
}
# 일본 안의 지역 구분 (이름, 지도 색). 공개된 곳이 있는 지역만 보여요.
REGIONS = {
  "hokkaido": ("홋카이도", "#2f7fc1"), "tohoku": ("도호쿠", "#6a55b8"), "kanto": ("간토", "#0f8a7d"), "chubu": ("중부", "#d1495b"),
  "kansai": ("간사이", "#c77700"), "chugoku": ("주고쿠·시코쿠", "#3f8f4f"), "kyushu": ("규슈·오키나와", "#c2459a"), "etc": ("그 밖의 지역", "#6e7078"),
}

def d(e): return e.get("dir", "japan")
def due(e): return dt.datetime.fromisoformat(e["release_at"].replace("Z", "+00:00")) <= now

for e in eps:
    src = f"_upcoming/{d(e)}/{e['slug']}.html"
    if due(e) and os.path.exists(src):
        os.makedirs(d(e), exist_ok=True)
        shutil.move(src, f"{d(e)}/{e['slug']}.html")

live = [e for e in eps if os.path.exists(f"{d(e)}/{e['slug']}.html")]
newest = max(live, key=lambda e: e["release_at"])
# 메인 맨 위 NEW 자리: 가장 최근 편 + 그보다 3일 안에 공개된 편, 최대 NEW_MAX 곳을 함께 보여줘요
NEW_MAX = 2
_t = lambda e: dt.datetime.fromisoformat(e["release_at"].replace("Z", "+00:00"))
news = [e for e in sorted(live, key=_t, reverse=True) if _t(newest) - _t(e) <= dt.timedelta(days=3)][:NEW_MAX]
series_of = lambda e: e.get("series", "top10")
def group_of(e):
    """어느 메뉴에 넣을지: group 을 적으면 그대로, 없으면 series(옛 이름)와 world.json 의 대륙으로 정해요."""
    if e.get("group"): return e["group"]
    s = series_of(e)
    if s in GROUPS: return s
    if s in ("winter", "top10"): return "japan"
    c = WORLD["places"].get(e["slug"], {}).get("cont", "asia")
    return next((g for g, x in GROUPS.items() if c in x.get("maps", [])), "asia")
region_of = lambda e: e.get("region") if e.get("region") in REGIONS else "etc"

def cov(e, pre=""):
    return e.get("cover") or f'{pre}assets/img/covers/{e["slug"]}.jpg'

WORLD = json.load(open("tools/world.json")) if os.path.exists("tools/world.json") else {"places": {}, "cont": {}, "order": []}
KICK = {"winter": "겨울", "korea": "국내", "top10": "일본", "natgeo": "2027 세계", "special": "특별편"}
def title_ov(e):
    """표지에 이름이 안 들어간 편은 카드 위에 '겨울 / 도시 이름 / 한 줄 소개'를 얹어요. (앞으로 올리는 편은 기본으로 표시)"""
    if e.get("title_on_cover"): return ""
    k = WORLD["cont"].get(WORLD["places"].get(e["slug"], {}).get("cont", ""), {}).get("name") if series_of(e) == "world" else KICK.get(series_of(e), "")
    return (f'<span class="ttl">{f"<small>{e_(k)}</small>" if k else ""}<strong{' class="long"' if len(e["name"]) >= 4 else ""}>{e_(e["name"])}</strong>'
            f'<em>{e_(e.get("tag") or e.get("feature", ""))}</em></span>')

def card(e, pre=""):
    if e in live:
        return f'    <a class="card live" href="{pre}{d(e)}/{e["slug"]}.html"><img src="{cov(e, pre)}" alt="{e_(e["name"])}">{title_ov(e)}{'<span class="rank">NEW</span>' if e in news else ""}<span class="go">지금 보기 →</span></a>'
    return f'    <div class="card empty locked"><div>{e_(e["name"])}<small>곧 공개</small></div></div>'

order = list(GROUPS)
shown = [e for e in eps if e["release_at"] < "2090"]
of = {g: [e for e in shown if group_of(e) == g] for g in order}
live_of = {g: sorted((e for e in of[g] if e in live), key=lambda e: e["release_at"], reverse=True) for g in order}
def feat(e):
    return f'''    <a class="feature" href="{d(e)}/{e['slug']}.html">
      <img src="{cov(e)}" alt="{e_(e['name'])}">
      <div><span class="new">NEW</span><b>{e_(e['feature'])}</b><p>{e_(e['sub'])}</p><span class="cta">자세히 보기 →</span></div>
    </a>'''
feats = "\n".join(feat(e) for e in news)
hero = f'''<section class="hero">
    <span class="pill">1분여행</span>
    <h1>1분이면 떠나는<br>세계 여행</h1>
    <p class="lead">{LEAD}</p>
{feats}
  </section>
  <div class="rule"></div>'''
def tile(g):
    n = len(live_of[g]); x = GROUPS[g]
    img = x["tile"] if "tile" in x else cov(live_of[g][0]) if n else ""
    bg = f'<img src="{img}" alt="">' if n and img else ""
    return f'    <a class="tile{"" if n else " wait"}" href="series/{g}.html">{bg}<span><i>{x["icon"]}</i><b>{x["nav"]}</b><small>{f"{n}곳 보기" if n else "준비 중"}</small></span></a>'
secs = ['  <h2>어디로 떠날까요?</h2>\n  <div class="tiles" id="regions">\n' + "\n".join(tile(g) for g in order) + "\n  </div>"]
HOME_MAX = 6  # 메인에는 최근 6곳만, 나머지는 '모두 보기'로
for g in order:
    L = live_of[g]
    if not L: continue
    more = f'\n  <p><a class="btn" href="series/{g}.html">{GROUPS[g]["nav"]} {len(L)}곳 지도로 모두 보기 →</a></p>' if len(L) > HOME_MAX else ""
    secs.append(f'''  <h2>{GROUPS[g]["icon"]} {GROUPS[g]["nav"]}</h2>
  <p class="lead" style="margin:-6px 0 16px">{GROUPS[g]["lead"]}</p>
  <div class="grid">
{chr(10).join(card(e) for e in L[:HOME_MAX])}
  </div>{more}''')

idx = open("index.html").read()
idx = re.sub(r"<!--HERO-->.*?<!--/HERO-->", "<!--HERO-->\n  " + hero + "\n  <!--/HERO-->", idx, flags=re.S)
idx = re.sub(r"<!--SECTIONS-->.*?<!--/SECTIONS-->", "<!--SECTIONS-->\n" + "\n\n".join(secs) + "\n  <!--/SECTIONS-->", idx, flags=re.S)
open("index.html", "w").write(idx)

# ---------- 상단 바로가기 버튼 + 시리즈별 페이지 ----------
# 버튼 순서 = GROUPS 순서
def header(pre, active=None):
    btns = "".join(f'<a class="{"on" if k == active else ""}" href="{pre}series/{k}.html">{e_(GROUPS[k]["nav"])}</a>' for k in order)
    return (f'<header class="top"><div class="wrap">\n  <a class="logo" href="{pre or "./"}"><span class="dot">1</span>1분여행</a>\n'
            f'  <a class="ig" href="https://www.instagram.com/1min_traveler/" target="_blank" rel="noopener">@1min_traveler</a>\n</div>\n'
            f'<nav class="snav"><div class="wrap">{btns}</div></nav>'
            + ("<script>(function(){var a=document.querySelector('.snav .on');if(a)a.parentNode.scrollLeft=a.offsetLeft-60})()</script>" if active else "") + '</header>')
def put_header(path, pre, active=None):
    t = open(path).read()
    t2 = re.sub(r'<header class="top">.*?</header>', lambda m: header(pre, active), t, count=1, flags=re.S)
    if active:  # 상세 페이지의 '← 목록' 링크를 해당 시리즈 페이지로
        t2 = re.sub(r'<a class="back" href="[^"]*">[^<]*</a>', f'<a class="back" href="{pre}series/{active}.html">← {e_(GROUPS[active]["nav"])} 목록</a>', t2, count=1)
    if t2 != t: open(path, "w").write(t2)

os.makedirs("series", exist_ok=True)
MAPS = {"japan": json.load(open("tools/jpmap.json")), "korea": json.load(open("tools/krmap.json"))}
def jpmap(items, JM):
    """지도 + 사진 핀. 좌표는 tools/jpmap.json·krmap.json 의 P(점)·PIN(사진 위치). 일본(지역별 색)·한국 공용."""
    W, H = JM["W"], JM["H"]
    for e in items:  # 지도에 자리를 안 정한 새 일본 편은 ll(위도·경도)만 있어도 표시
        if e["slug"] not in JM["P"] and e.get("ll") and "LL" in JM:
            a = JM["LL"]; merc = lambda la: math.log(math.tan(math.pi / 4 + math.radians(la) / 2))
            x, y = a[0] + a[1] * e["ll"][1], a[2] + a[3] * merc(e["ll"][0])
            JM["P"][e["slug"]] = [round(x, 1), round(y, 1)]
        if e["slug"] in JM["P"] and e["slug"] not in JM["PIN"]:
            x, y = JM["P"][e["slug"]]; JM["PIN"][e["slug"]] = [min(W - 90, x + 110), min(H - 130, y + 70)]
    pts = [e for e in items if e in live and e["slug"] in JM["PIN"]]
    if not pts: return ""
    svg = [f'<svg viewBox="0 0 {W} {H}" aria-hidden="true">', f'<path class="land" d="{JM["main"]}"/>']
    if "inset" in JM and any(e["slug"] == "okinawa" for e in pts):
        ix, iy = JM["ins"]
        svg.append(f'<g transform="translate({ix},{iy})"><rect class="inset" width="{JM["insW"]}" height="{JM["insH"]:.0f}" rx="14"/><path class="land" d="{JM["inset"]}"/>'
                   f'<text x="12" y="{JM["insH"]-12:.0f}" class="ilab">오키나와</text></g>')
    pins, lines, dots = [], [], []
    for e in pts:
        (x, y), (px, py) = JM["P"][e["slug"]], JM["PIN"][e["slug"]]
        c = REGIONS[region_of(e)][1] if group_of(e) == "japan" else "#e5483b"
        lines.append(f'<line x1="{x}" y1="{y}" x2="{px}" y2="{py}" style="stroke:{c}"/>'); dots.append(f'<circle cx="{x}" cy="{y}" r="9" style="fill:{c}"/>')
        pins.append(f'<a class="pin" style="left:{px/W*100:.2f}%;top:{py/H*100:.2f}%;--c:{c}" href="../{d(e)}/{e["slug"]}.html">'
                    f'<img src="{cov(e, "../")}" alt=""><span>{e_(e["name"])}</span></a>')
    return '  <div class="jpmap">' + "".join(svg + lines + dots) + "</svg>" + "".join(pins) + '</div>\n'

def grid(items): return '  <div class="grid">\n' + "\n".join(card(e, "../") for e in items) + "\n  </div>"

def japan_body(items):
    regs = [r for r in REGIONS if any(region_of(e) == r for e in items)]
    nav = "".join(f'<a href="#{r}"><i style="background:{REGIONS[r][1]}"></i>{REGIONS[r][0]}</a>' for r in regs)
    out = [f'  <nav class="ctabs">{nav}</nav>\n' + jpmap(items, MAPS["japan"])]
    for r in regs:
        L = [e for e in items if region_of(e) == r]
        out.append(f'  <h2 class="reg" id="{r}"><i style="background:{REGIONS[r][1]}"></i>{REGIONS[r][0]} <small>{len(L)}곳</small></h2>\n' + grid(L))
    return "\n".join(out)

def world_body(g, items):
    """대륙 지도에 공개된 곳은 사진 핀, 아직인 곳은 회색 점으로 표시."""
    out = []; bys = {e["slug"]: e for e in items}
    for ck in GROUPS[g]["maps"]:
        C = WORLD["cont"][ck]; x0, y0, W, H = C.get("view", [0, 0, C["W"], C["H"]])
        slugs = [sl for sl in WORLD["order"] if WORLD["places"][sl]["cont"] == ck]
        slugs += [sl for sl, p_ in WORLD["places"].items() if p_["cont"] == ck and sl not in slugs]
        livep = [bys[sl] for sl in slugs if sl in bys and bys[sl] in live]
        path = WORLD["cont"][C["same_as"]]["path"] if "same_as" in C else C["path"]
        svg = [f'<svg viewBox="{x0} {y0} {W} {H}" aria-hidden="true"><path class="land" d="{path}"/>']; pins = []
        k = W / 1000  # 확대한 지도에서도 점·글자 크기를 같게
        for sl in slugs:
            x, y = WORLD["places"][sl]["xy"]; e = bys.get(sl)
            if e and e in live:
                px, py = WORLD["places"][sl].get("pin", [x, max(y0 + 70 * k, y - 90 * k)])
                svg.append(f'<line x1="{x}" y1="{y}" x2="{px}" y2="{py}"/><circle cx="{x}" cy="{y}" r="{9*k:.1f}"/>')
                pins.append(f'<a class="pin" style="left:{(px-x0)/W*100:.2f}%;top:{(py-y0)/H*100:.2f}%" href="../{d(e)}/{e["slug"]}.html"><img src="{cov(e, "../")}" alt=""><span>{e_(e["name"])}</span></a>')
            else:
                side = "end" if x > x0 + W * .85 else "start" if x < x0 + W * .15 else "middle"
                svg.append(f'<circle class="soon" cx="{x}" cy="{y}" r="{8*k:.1f}"/><text class="soonlab" x="{x}" y="{y+30*k:.0f}" text-anchor="{side}" style="font-size:{30*k:.0f}px">{e_(WORLD["places"][sl]["name"])}</text>')
        head = f'  <h2 id="{ck}">{e_(C["name"])}</h2>\n' if len(GROUPS[g]["maps"]) > 1 else ""
        wait = len(slugs) - len(livep)
        out.append(head + (f'  <p class="lead" style="margin:0 0 12px">회색 점은 앞으로 공개할 곳이에요.</p>\n' if wait else "")
                   + f'  <div class="jpmap wmap">{"".join(svg)}</svg>{"".join(pins)}</div>\n' + (grid(livep) if livep else '  <div class="note">아직 공개된 곳이 없어요. 첫 여행지를 준비하고 있어요.</div>'))
    # 지도에 없는 편도 카드로는 꼭 보여주기
    rest = [e for e in items if e in live and WORLD["places"].get(e["slug"], {}).get("cont") not in GROUPS[g]["maps"]]
    if rest: out.append(grid(rest))
    if g == "asia": out.append('  <p class="lead" style="margin:22px 0 0">일본과 한국은 따로 모았어요.</p>\n  <p><a class="btn" href="japan.html">🇯🇵 일본 보기 →</a> <a class="btn" href="korea.html">🇰🇷 한국 보기 →</a></p>')
    return "\n\n".join(out)

foot = open("index.html").read()
foot = foot[foot.index("<footer>"):].replace('href="privacy.html"', 'href="../privacy.html"')
for k in order:
    cfg = GROUPS[k]
    items = live_of[k]
    cover = items[0] if items else newest
    body = japan_body(items) if k == "japan" else world_body(k, items) if cfg.get("maps") else (jpmap(items, MAPS[k]) if k in MAPS else "") + grid(items)
    page = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e_(cfg["nav"])}{" 여행지" if k != "special" else ""} 모아보기 | 1분여행</title>
<meta name="description" content="{e_(cfg["lead"])}">
<meta property="og:title" content="1분여행 · {e_(cfg["nav"])}">
<meta property="og:description" content="{e_(cfg["lead"])}">
<meta property="og:image" content="{cov(cover, "https://1mintraveler.github.io/")}">
<link rel="stylesheet" href="../assets/style.css">
</head>
<body>
{header("../", k)}

<main class="wrap">
  <section class="hero" style="padding-top:24px">
    <span class="pill">{cfg["nav"]}{f" · {len(items)}곳" if items else " · 준비 중"}</span>
    <h1>{cfg["h1"]}</h1>
    <p class="lead">{cfg["lead"]}</p>
  </section>
{body}
  <p style="margin:28px 0 8px"><a class="back" href="../">← 1분여행 홈으로</a></p>
</main>

{foot}"""
    open(f"series/{k}.html", "w").write(page)

# 예전 주소(인스타·블로그에 걸린 링크)로 들어와도 새 페이지로 넘어가요
for old_, new_ in {"winter": "japan.html", "top10": "japan.html", "world": "../#regions"}.items():
    open(f"series/{old_}.html", "w").write(f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>1분여행</title>
<meta name="robots" content="noindex"><link rel="canonical" href="https://1mintraveler.github.io/{"series/japan.html" if new_ == "japan.html" else ""}">
<meta http-equiv="refresh" content="0;url={new_}"></head><body><p><a href="{new_}">새 페이지로 이동하기</a></p></body></html>
''')

put_header("index.html", "")
for e in eps:
    for path, pre in ((f"{d(e)}/{e['slug']}.html", "../"), (f"_upcoming/{d(e)}/{e['slug']}.html", "../")):
        if os.path.exists(path): put_header(path, pre, group_of(e))
if os.path.exists("privacy.html"): put_header("privacy.html", "")

# ---------- 지역 페이지 동선 지도 (tools/routes.json) ----------
ROUTES = json.load(open("tools/routes.json")) if os.path.exists("tools/routes.json") else {}
LEG = {"walk": ("#ef7229", "걷기"), "transit": ("#1b2a44", "기차 · 전차 · 지하철"), "car": ("#7b8ca3", "버스 · 차"), "boat": ("#1f8fbf", "배"), "rope": ("#e5483b", "로프웨이")}
def route_block(slug):
    r = ROUTES[slug]; st = r["stops"]
    modes = [m for m in dict.fromkeys(x[4] for x in st[:-1]) if m]
    legend = "".join(f'<span><i style="border-color:{LEG[m][0]}"></i>{LEG[m][1]}</span>' for m in modes)
    lis = "".join(f'<li><b>{i+1}</b>{e_(x[0])}<small>{e_(x[3])}</small></li>' for i, x in enumerate(st))
    data = e_(json.dumps(r, ensure_ascii=False), quote=True)
    return (f'<!--ROUTE-->\n  <h2>🗺️ {e_(r.get("title", "하루 동선 지도"))}</h2>\n  <p class="lead" style="margin:-6px 0 12px">{e_(r["note"])}</p>\n'
            f'  <div class="rmap" id="rmap" data-route="{data}"></div>\n  <div class="rlegend">{legend}</div>\n  <ol class="rlist">{lis}</ol>\n'
            f'  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css">\n'
            f'  <script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js" defer></script>\n  <script src="../assets/route.js" defer></script>\n  <!--/ROUTE-->')
for e in eps:
    if e["slug"] not in ROUTES: continue
    for path in (f"{d(e)}/{e['slug']}.html", f"_upcoming/{d(e)}/{e['slug']}.html"):
        if not os.path.exists(path): continue
        t = open(path).read(); blk = route_block(e["slug"])
        if "<!--ROUTE-->" in t:
            t2 = re.sub(r"<!--ROUTE-->.*?<!--/ROUTE-->", lambda m: blk, t, flags=re.S)
        else:
            i = t.find("<h2>", t.find("<h2>한눈에 보기</h2>") + 5)
            t2 = t[:i] + blk + "\n\n  " + t[i:]
        if t2 != t: open(path, "w").write(t2)

# ---------- CSS/JS 캐시 갱신: 파일이 바뀌면 ?v= 값이 바뀌어 폰에서도 새로 받아요 ----------
import hashlib, glob as _g
ver = {f: hashlib.md5(open(f"assets/{f}", "rb").read()).hexdigest()[:8] for f in ("style.css", "aff.js", "route.js", "photos.js") if os.path.exists(f"assets/{f}")}
for path in _g.glob("*.html") + _g.glob("*/*.html") + _g.glob("_upcoming/*/*.html"):
    t = open(path).read(); t2 = t
    for f, v in ver.items():
        t2 = re.sub(r'(assets/' + re.escape(f) + r')(\?v=\w+)?"', r'\1?v=' + v + '"', t2)
    if t2 != t: open(path, "w").write(t2)

today = now.astimezone(dt.timezone(dt.timedelta(hours=9))).date().isoformat()
old = open("sitemap.xml").read() if os.path.exists("sitemap.xml") else ""
def lastmod(url, default):
    m = re.search(re.escape(url) + r"</loc><lastmod>([^<]+)", old)
    return m.group(1) if m else default
base = "https://1mintraveler.github.io/"
urls = [(base, today)] + [(f"{base}{d(e)}/{e['slug']}.html", lastmod(f"{base}{d(e)}/{e['slug']}.html", today)) for e in sorted(live, key=lambda e: e["release_at"])]
urls += [(f"{base}series/{k}.html", lastmod(f"{base}series/{k}.html", today)) for k in order]
if os.path.exists("japan/flight.html"): urls.append((f"{base}japan/flight.html", lastmod(f"{base}japan/flight.html", today)))  # 항공권 날짜 찾기 (편이 아니라 도구 페이지)
urls.append((f"{base}privacy.html", lastmod(f"{base}privacy.html", today)))
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{u}</loc><lastmod>{d_}</lastmod></url>\n" for u, d_ in urls) + "</urlset>\n"
open("sitemap.xml", "w").write(sm)
print("live:", [e["slug"] for e in live], "order:", order)
