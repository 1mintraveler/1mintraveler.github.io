"""예약 시각이 지난 편의 상세 페이지를 공개하고 메인·사이트맵을 갱신합니다.
_upcoming/<dir>/<slug>.html → <dir>/<slug>.html 로 옮기고 (dir 기본값 japan),
index.html 의 <!--HERO--> / <!--SECTIONS--> 구간과 sitemap.xml 을 다시 만듭니다.
메인 화면은 '가장 최근에 공개된 편이 속한 시리즈'를 맨 위(히어로)에 두고,
나머지 시리즈는 최근 공개 순으로 아래에 쌓습니다. 끝난 시리즈는 자연히 아래로 내려갑니다."""
import json, os, shutil, datetime as dt, re, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
eps = json.load(open("tools/episodes.json"))
now = dt.datetime.now(dt.timezone.utc)
e_ = html.escape

SERIES = {
  "world": dict(nav="세계", title="🌍 1분 세계여행", lead="대륙별로 모아보는 세계 여행. 내셔널지오그래픽이 뽑은 2027 가볼 곳부터 하나씩 채워가요.",
                pill="세계편", h1="1분이면 떠나는<br>세계 여행", hero_lead="내셔널지오그래픽 Best of the World 2027에 오른 25곳을 대륙별로 채워가요. 릴스로 1분 만에 먼저 보고, 여기서 가는 법·코스·숙소·체험까지 확인하세요.", map="world"),
  "korea": dict(nav="국내 여행", title="🇰🇷 1분 국내 여행", lead="지금 가기 좋은 국내 여행지와 축제를 지도와 함께 정리해요.",
                pill="한국편", h1="1분이면 떠나는<br>국내 여행", hero_lead="1년에 한 번 열리는 축제부터 주말에 다녀오기 좋은 곳까지. 릴스로 1분 만에 먼저 보고, 여기서 기간·요금·가는 법을 확인하세요.", map="kr"),
  "natgeo": dict(nav="세계 2027", title="🌍 내셔널지오그래픽이 뽑은 2027 가볼 곳", lead="내셔널지오그래픽 Best of the World 2027에 오른 25곳을 1분 영상과 코스로 정리해요.",
                 pill="세계편", h1="내셔널지오그래픽이 뽑은<br>2027 꼭 가볼 곳 25", hero_lead="세계 여행 전문가들이 고른 2027년의 여행지 25곳. 릴스로 1분 만에 먼저 보고, 여기서 코스와 숙소·입장권까지 확인하세요."),
  "special": dict(nav="특별편", title="🎠 1분여행 특별편", lead="AI로 그린 꿈의 장소와, 실제로 갈 수 있는 곳을 이어드려요.",
                  pill="특별편", h1="어릴 적 꿈꾸던 그곳,<br>실제로 가볼까요?", hero_lead="AI로 그린 상상 속 테마파크에서 시작해, 실제로 갈 수 있는 디즈니·유니버설까지. 이용권과 근처 호텔을 한 번에 정리했어요."),
  "winter": dict(nav="겨울 일본", title="❄️ 겨울 일본 여행", lead="눈 내린 일본을 1분 만에. 겨울에만 볼 수 있는 풍경과 코스를 모았어요.",
                 pill="겨울편", h1="겨울에만 볼 수 있는<br>일본", hero_lead="눈 내린 일본을 1분 만에. 겨울에만 볼 수 있는 풍경과 코스를 모았어요.", map="jp"),
  "top10": dict(nav="일본 TOP 10", title="🇯🇵 일본인이 가장 만족한 여행지 TOP 10", lead="2026 자란 조사 종합 만족도 순위를 바탕으로 각 지역의 코스와 맛집·숙소를 정리했어요.",
                pill="일본편", h1="일본인이 가장 만족한<br>여행지 TOP 10", hero_lead="2026 자란 조사 종합 만족도 순위를 바탕으로, 각 지역의 하루 코스와 맛집·숙소를 정리했어요. 릴스로 1분 만에 먼저 보고, 여기서 자세히 확인하세요.", map="jp"),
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
series_of = lambda e: e.get("series", "top10")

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
        return f'    <a class="card live" href="{pre}{d(e)}/{e["slug"]}.html"><img src="{cov(e, pre)}" alt="{e_(e["name"])}">{title_ov(e)}<span class="rank">{e_(e["rank"])}</span><span class="go">지금 보기 →</span></a>'
    return f'    <div class="card empty locked"><div>{e_(e["rank"])}<small>곧 공개</small></div></div>'

# 시리즈 순서: 가장 최근 공개 편 기준 내림차순. 공개된 편이 없는 시리즈는 숨김.
order = sorted({series_of(e) for e in live}, key=lambda s: max(x["release_at"] for x in live if series_of(x) == s), reverse=True)
top = SERIES[series_of(newest)]
hero = f'''<section class="hero">
    <span class="pill">{top["pill"]}</span>
    <h1>{top["h1"]}</h1>
    <p class="lead">{top["hero_lead"]}</p>
    <a class="feature" href="{d(newest)}/{newest['slug']}.html">
      <img src="{cov(newest)}" alt="{e_(newest['name'])}">
      <div><span class="new">NEW</span><b>{e_(newest['feature'])}</b><p>{e_(newest['sub'])}</p><span class="cta">자세히 보기 →</span></div>
    </a>
  </section>
  <div class="rule"></div>'''
secs = []
for s in order:
    cfg = SERIES[s]
    cards = "\n".join(card(e) for e in eps if series_of(e) == s and e["release_at"] < "2090")
    secs.append(f'''  <h2>{cfg["title"]}</h2>
  <p class="lead" style="margin:-6px 0 16px">{cfg["lead"]}</p>
  <div class="grid">
{cards}
  </div>''')

idx = open("index.html").read()
idx = re.sub(r"<!--HERO-->.*?<!--/HERO-->", "<!--HERO-->\n  " + hero + "\n  <!--/HERO-->", idx, flags=re.S)
idx = re.sub(r"<!--SECTIONS-->.*?<!--/SECTIONS-->", "<!--SECTIONS-->\n" + "\n\n".join(secs) + "\n  <!--/SECTIONS-->", idx, flags=re.S)
open("index.html", "w").write(idx)

# ---------- 상단 바로가기 버튼 + 시리즈별 페이지 ----------
# 버튼 순서 = 메인 화면 시리즈 순서(최근 공개 순). 공개된 편이 있는 시리즈만 버튼이 생겨요.
def header(pre, active=None):
    btns = "".join(f'<a class="{"on" if k == active else ""}" href="{pre}series/{k}.html">{e_(SERIES[k]["nav"])}</a>' for k in order)
    return (f'<header class="top"><div class="wrap">\n  <a class="logo" href="{pre or "./"}"><span class="dot">1</span>1분여행</a>\n'
            f'  <a class="ig" href="https://www.instagram.com/1min_traveler/" target="_blank" rel="noopener">@1min_traveler</a>\n</div>\n'
            f'<nav class="snav"><div class="wrap">{btns}</div></nav></header>')
def put_header(path, pre, active=None):
    t = open(path).read()
    t2 = re.sub(r'<header class="top">.*?</header>', lambda m: header(pre, active), t, count=1, flags=re.S)
    if active:  # 상세 페이지의 '← 목록' 링크를 해당 시리즈 페이지로
        t2 = re.sub(r'<a class="back" href="[^"]*">[^<]*</a>', f'<a class="back" href="{pre}series/{active}.html">← {e_(SERIES[active]["nav"])} 목록</a>', t2, count=1)
    if t2 != t: open(path, "w").write(t2)

os.makedirs("series", exist_ok=True)
MAPS = {"jp": json.load(open("tools/jpmap.json")), "kr": json.load(open("tools/krmap.json")), "world": None}
def jpmap(items, JM):
    """지도 + 지역 사진 핀. 지도 좌표(PIN)가 있는 공개 편만 표시. 일본(jp)·한국(kr) 공용."""
    W, H = JM["W"], JM["H"]
    pts = [e for e in items if e in live and e["slug"] in JM["PIN"]]
    if not pts: return ""
    svg = [f'<svg viewBox="0 0 {W} {H}" aria-hidden="true">', f'<path class="land" d="{JM["main"]}"/>']
    if "inset" in JM and any(e["slug"] == "okinawa" for e in pts):
        ix, iy = JM["ins"]
        svg.append(f'<g transform="translate({ix},{iy})"><rect class="inset" width="{JM["insW"]}" height="{JM["insH"]:.0f}" rx="14"/><path class="land" d="{JM["inset"]}"/>'
                   f'<text x="12" y="{JM["insH"]-12:.0f}" class="ilab">오키나와</text></g>')
    pins = []
    for e in pts:
        (x, y), (px, py) = JM["P"][e["slug"]], JM["PIN"][e["slug"]]
        svg.append(f'<line x1="{x}" y1="{y}" x2="{px}" y2="{py}"/><circle cx="{x}" cy="{y}" r="9"/>')
        pins.append(f'<a class="pin" style="left:{px/W*100:.2f}%;top:{py/H*100:.2f}%" href="../{d(e)}/{e["slug"]}.html">'
                    f'<img src="{cov(e, "../")}" alt=""><b>{e_(e["rank"])}</b><span>{e_(e["name"])}</span></a>')
    svg.append("</svg>")
    return '  <div class="jpmap">' + "".join(svg) + "".join(pins) + '</div>\n'

def body_grid(cfg, items):
    return (f'''  <h2>{cfg["title"]}</h2>
  <p class="lead" style="margin:-6px 0 16px">공개된 편 {sum(e in live for e in items)}개 · 전체 {len(items)}편</p>
  <div class="grid">
{chr(10).join(card(e, "../") for e in items)}
  </div>''')

def world_sections(items):
    """세계편: 대륙마다 칸을 나누고, 대륙 지도에 공개된 곳은 사진 핀, 아직인 곳은 회색 점으로 표시."""
    out = []
    bys = {e["slug"]: e for e in items}
    for ck, C in WORLD["cont"].items():
        slugs = [sl for sl in WORLD["order"] if WORLD["places"][sl]["cont"] == ck]
        livep = [bys[sl] for sl in slugs if sl in bys and bys[sl] in live]
        W, H = C["W"], C["H"]
        svg = [f'<svg viewBox="0 0 {W} {H}" aria-hidden="true"><path class="land" d="{C["path"]}"/>']
        pins = []
        for sl in slugs:
            x, y = WORLD["places"][sl]["xy"]; e = bys.get(sl)
            if e and e in live:
                px, py = WORLD["places"][sl].get("pin", [x, max(70, y - 90)])
                svg.append(f'<line x1="{x}" y1="{y}" x2="{px}" y2="{py}"/><circle cx="{x}" cy="{y}" r="9"/>')
                pins.append(f'<a class="pin" style="left:{px/W*100:.2f}%;top:{py/H*100:.2f}%" href="../{d(e)}/{e["slug"]}.html">'
                            f'<img src="{cov(e, "../")}" alt=""><span>{e_(e["name"])}</span></a>')
            else:
                svg.append(f'<circle class="soon" cx="{x}" cy="{y}" r="8"/><text class="soonlab" x="{x}" y="{y+30}" text-anchor="middle">{e_(WORLD["places"][sl]["name"])}</text>')
        svg.append("</svg>")
        cards = "\n".join(card(e, "../") for e in livep) or '    <p class="lead" style="grid-column:1/-1;margin:0">곧 첫 여행지가 공개돼요.</p>'
        out.append(f'''  <h2 id="{ck}">{e_(C["name"])}</h2>
  <p class="lead" style="margin:-6px 0 12px">공개 {len(livep)}곳 · 예정 {len(slugs) - len(livep)}곳 — 회색 점은 곧 공개될 곳이에요</p>
  <div class="jpmap wmap">{"".join(svg)}{"".join(pins)}</div>
  <div class="grid">
{cards}
  </div>''')
    nav = "".join(f'<a href="#{ck}">{e_(C["name"])}</a>' for ck, C in WORLD["cont"].items())
    return f'  <nav class="ctabs">{nav}</nav>\n' + "\n\n".join(out) + "\n"

foot = open("index.html").read()
foot = foot[foot.index("<footer>"):].replace('href="privacy.html"', 'href="../privacy.html"')
for k in order:
    cfg = SERIES[k]
    items = [e for e in eps if series_of(e) == k and e["release_at"] < "2090"]
    cover = max((e for e in items if e in live), key=lambda e: e["release_at"])
    page = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e_(cfg["nav"])} 모아보기 | 1분여행</title>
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
    <span class="pill">{cfg["pill"]}</span>
    <h1>{cfg["h1"]}</h1>
    <p class="lead">{cfg["hero_lead"]}</p>
  </section>
{world_sections(items) if k == "world" else (jpmap(items, MAPS[cfg["map"]]) if cfg.get("map") else "") + body_grid(cfg, items)}
  <p style="margin:28px 0 8px"><a class="back" href="../">← 1분여행 홈으로</a></p>
</main>

{foot}"""
    open(f"series/{k}.html", "w").write(page)

put_header("index.html", "")
for e in eps:
    for path, pre in ((f"{d(e)}/{e['slug']}.html", "../"), (f"_upcoming/{d(e)}/{e['slug']}.html", "../")):
        if os.path.exists(path): put_header(path, pre, series_of(e))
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
    return (f'<!--ROUTE-->\n  <h2>🗺️ 하루 동선 지도</h2>\n  <p class="lead" style="margin:-6px 0 12px">{e_(r["note"])}</p>\n'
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
ver = {f: hashlib.md5(open(f"assets/{f}", "rb").read()).hexdigest()[:8] for f in ("style.css", "aff.js", "route.js") if os.path.exists(f"assets/{f}")}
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
urls.append((f"{base}privacy.html", lastmod(f"{base}privacy.html", today)))
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{u}</loc><lastmod>{d_}</lastmod></url>\n" for u, d_ in urls) + "</urlset>\n"
open("sitemap.xml", "w").write(sm)
print("live:", [e["slug"] for e in live], "order:", order)
