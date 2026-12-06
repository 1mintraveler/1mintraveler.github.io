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
  "natgeo": dict(title="🌍 내셔널지오그래픽이 뽑은 2027 가볼 곳", lead="내셔널지오그래픽 Best of the World 2027에 오른 25곳을 1분 영상과 코스로 정리해요.",
                 pill="세계편", h1="내셔널지오그래픽이 뽑은<br>2027 꼭 가볼 곳 25", hero_lead="세계 여행 전문가들이 고른 2027년의 여행지 25곳. 릴스로 1분 만에 먼저 보고, 여기서 코스와 숙소·입장권까지 확인하세요."),
  "special": dict(title="🎠 1분여행 특별편", lead="AI로 그린 꿈의 장소와, 실제로 갈 수 있는 곳을 이어드려요.",
                  pill="특별편", h1="어릴 적 꿈꾸던 그곳,<br>실제로 가볼까요?", hero_lead="AI로 그린 상상 속 테마파크에서 시작해, 실제로 갈 수 있는 디즈니·유니버설까지. 이용권과 근처 호텔을 한 번에 정리했어요."),
  "winter": dict(title="❄️ 겨울 일본 여행", lead="눈 내린 일본을 1분 만에. 겨울에만 볼 수 있는 풍경과 코스를 모았어요.",
                 pill="겨울편", h1="겨울에만 볼 수 있는<br>일본", hero_lead="눈 내린 일본을 1분 만에. 겨울에만 볼 수 있는 풍경과 코스를 모았어요."),
  "top10": dict(title="🇯🇵 일본인이 가장 만족한 여행지 TOP 10", lead="2026 자란 조사 종합 만족도 순위를 바탕으로 각 지역의 코스와 맛집·숙소를 정리했어요.",
                pill="일본편", h1="일본인이 가장 만족한<br>여행지 TOP 10", hero_lead="2026 자란 조사 종합 만족도 순위를 바탕으로, 각 지역의 하루 코스와 맛집·숙소를 정리했어요. 릴스로 1분 만에 먼저 보고, 여기서 자세히 확인하세요."),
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

def card(e):
    if e in live:
        return f'    <a class="card live" href="{d(e)}/{e["slug"]}.html"><img src="assets/img/covers/{e["slug"]}.jpg" alt="{e_(e["name"])}"><span class="rank">{e_(e["rank"])}</span><span class="go">지금 보기 →</span></a>'
    return f'    <div class="card empty locked"><div>{e_(e["rank"])}<small>곧 공개</small></div></div>'

# 시리즈 순서: 가장 최근 공개 편 기준 내림차순. 공개된 편이 없는 시리즈는 숨김.
order = sorted({series_of(e) for e in live}, key=lambda s: max(x["release_at"] for x in live if series_of(x) == s), reverse=True)
top = SERIES[series_of(newest)]
hero = f'''<section class="hero">
    <span class="pill">{top["pill"]}</span>
    <h1>{top["h1"]}</h1>
    <p class="lead">{top["hero_lead"]}</p>
    <a class="feature" href="{d(newest)}/{newest['slug']}.html">
      <img src="assets/img/covers/{newest['slug']}.jpg" alt="{e_(newest['name'])}">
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

today = now.astimezone(dt.timezone(dt.timedelta(hours=9))).date().isoformat()
old = open("sitemap.xml").read() if os.path.exists("sitemap.xml") else ""
def lastmod(url, default):
    m = re.search(re.escape(url) + r"</loc><lastmod>([^<]+)", old)
    return m.group(1) if m else default
base = "https://1mintraveler.github.io/"
urls = [(base, today)] + [(f"{base}{d(e)}/{e['slug']}.html", lastmod(f"{base}{d(e)}/{e['slug']}.html", today)) for e in sorted(live, key=lambda e: e["release_at"])]
urls.append((f"{base}privacy.html", lastmod(f"{base}privacy.html", today)))
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{u}</loc><lastmod>{d_}</lastmod></url>\n" for u, d_ in urls) + "</urlset>\n"
open("sitemap.xml", "w").write(sm)
print("live:", [e["slug"] for e in live], "order:", order)
