"""예약 시각이 지난 편의 상세 페이지를 공개하고 메인·사이트맵을 갱신합니다.
_upcoming/japan/<slug>.html → japan/<slug>.html 로 옮기고,
index.html 의 <!--FEATURE--> / <!--GRID--> 구간과 sitemap.xml 을 다시 만듭니다.
변경이 있으면 종료 코드 0과 함께 'CHANGED'를 출력합니다."""
import json, os, shutil, datetime as dt, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
eps = json.load(open("tools/episodes.json"))
now = dt.datetime.now(dt.timezone.utc)
def due(e): return dt.datetime.fromisoformat(e["release_at"].replace("Z", "+00:00")) <= now

for e in eps:
    src = f"_upcoming/japan/{e['slug']}.html"
    if due(e) and os.path.exists(src):
        shutil.move(src, f"japan/{e['slug']}.html")

live = [e for e in eps if os.path.exists(f"japan/{e['slug']}.html")]
newest = max(live, key=lambda e: e["release_at"])
feature = f'''<a class="feature" href="japan/{newest['slug']}.html">
      <img src="assets/img/covers/{newest['slug']}.jpg" alt="{newest['name']}">
      <div><span class="new">NEW</span><b>{newest['feature']}</b><p>{newest['sub']}</p><span class="cta">자세히 보기 →</span></div>
    </a>'''
def build(series):
  cards = []
  for e in [x for x in eps if x.get("series","top10")==series]:
    if e in live:
      cards.append(f'    <a class="card live" href="japan/{e["slug"]}.html"><img src="assets/img/covers/{e["slug"]}.jpg" alt="{e["name"]}"><span class="rank">{e["rank"]}</span><span class="go">지금 보기 →</span></a>')
    else:
      cards.append(f'    <div class="card empty locked"><div>{e["rank"]}<small>곧 공개</small></div></div>')
  return "\n".join(cards)
grid = build("top10")
winter = build("winter")

idx = open("index.html").read()
idx = re.sub(r"<!--FEATURE-->.*?<!--/FEATURE-->", "<!--FEATURE-->\n    " + feature + "\n    <!--/FEATURE-->", idx, flags=re.S)
idx = re.sub(r"<!--GRID-->.*?<!--/GRID-->", "<!--GRID-->\n" + grid + "\n    <!--/GRID-->", idx, flags=re.S)
idx = re.sub(r"<!--WINTER-->.*?<!--/WINTER-->", "<!--WINTER-->\n" + winter + "\n    <!--/WINTER-->", idx, flags=re.S)
open("index.html", "w").write(idx)

today = now.astimezone(dt.timezone(dt.timedelta(hours=9))).date().isoformat()
old = open("sitemap.xml").read() if os.path.exists("sitemap.xml") else ""
def lastmod(url, default):
    m = re.search(re.escape(url) + r"</loc><lastmod>([^<]+)", old)
    return m.group(1) if m else default
base = "https://1mintraveler.github.io/"
urls = [(base, today)] + [(f"{base}japan/{e['slug']}.html", lastmod(f"{base}japan/{e['slug']}.html", today)) for e in sorted(live, key=lambda e: e["release_at"])]
urls.append((f"{base}privacy.html", lastmod(f"{base}privacy.html", today)))
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls) + "</urlset>\n"
open("sitemap.xml", "w").write(sm)
print("live:", [e["slug"] for e in live])
