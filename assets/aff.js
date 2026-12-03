/* 1분여행 제휴 링크 설정 — 여기 한 줄만 바꾸면 모든 페이지의 아고다 버튼에 적용됩니다.
   CJ 딥링크 앞부분 예: "https://www.anrdoezrs.net/click-1234567-15734090"
   비워두면 버튼은 아고다 도시 페이지로 바로 연결됩니다(수수료 없음). */
var AFF_AGODA_CJ = "https://www.anrdoezrs.net/click-101946137-17341241";
/* 클룩 제휴 링크 앞부분 (aid=146303) */
var AFF_KLOOK = "https://affiliate.klook.com/redirect?aid=146303&aff_adid=1615100&k_site=";
(function(){
  function apply(){
    var btns = document.querySelectorAll('a[data-agoda]');
    for (var i=0;i<btns.length;i++){
      var dest = btns[i].getAttribute('data-agoda');
      btns[i].href = AFF_AGODA_CJ ? AFF_AGODA_CJ + '?url=' + encodeURIComponent(dest) : dest;
    }
    var kl = document.querySelectorAll('a[data-klook]');
    for (var j=0;j<kl.length;j++){
      var kd = kl[j].getAttribute('data-klook');
      kl[j].href = AFF_KLOOK ? AFF_KLOOK + encodeURIComponent(kd) : kd;
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', apply); else apply();
})();
