# 1mintraveler.github.io

`tools/release.py` 가 30분마다 돌면서 메인·지역 페이지·메뉴·사이트맵을 다시 만들어요. `index.html` 의 HERO/SECTIONS 구간과 `series/*.html` 은 직접 고치지 말고 아래 파일을 고치세요.

## 새 여행지 넣기
1. 상세 페이지를 `_upcoming/<dir>/<slug>.html` 에 둡니다. (예: `_upcoming/japan/tokyo.html`)
2. `tools/episodes.json` 에 한 칸 추가합니다.
   - `slug`, `name`, `dir`, `release_at`(UTC), `feature`, `sub`, `tag`
   - `group`: 메뉴. `japan` `korea` `asia` `europe` `america` `oceania` `africa` `special`
   - `region`: 일본만. `hokkaido` `tohoku` `kanto` `chubu` `kansai` `chugoku` `kyushu`
   - `ll`: `[위도, 경도]`. 일본 지도에 자동으로 표시돼요. 사진이 겹치면 `tools/jpmap.json` 의 `PIN` 에서 위치를 정해요.
3. 표지는 `assets/img/covers/<slug>.jpg`.

- 한국 지도는 `tools/krmap.json` 의 `P`(점)·`PIN`(사진)에 좌표를 넣어요.
- 그 밖의 나라는 `tools/world.json` 의 `places` 에 있는 slug 와 같으면 회색 점이 사진으로 바뀌어요.
- 옛 이름 `series: winter/top10` 은 일본, `world` 는 대륙으로 자동 연결돼요.
- 옛 주소 `series/winter.html`, `top10.html`, `world.html` 은 새 페이지로 넘어가요.

## 장소 사진
`japan/sapporo.html` 처럼 `.ph` 안에 `button.pt` 와 `figure.pb` 를 넣고 `assets/photos.js` 를 불러옵니다. 촬영자·라이선스와 "사진 출처 보기"를 꼭 적어요.
