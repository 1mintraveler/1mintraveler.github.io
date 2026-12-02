/* 1분여행 제휴 링크 설정 — 여기 한 줄만 바꾸면 모든 페이지의 아고다 버튼에 적용됩니다.
   CJ 딥링크 앞부분 예: "https://www.anrdoezrs.net/click-1234567-15734090"
   비워두면 버튼은 아고다 도시 페이지로 바로 연결됩니다(수수료 없음). */
var AFF_AGODA_CJ = "https://www.anrdoezrs.net/click-101946137-17341241";
(function(){
  function apply(){
    var btns = document.querySelectorAll('a[data-agoda]');
    for (var i=0;i<btns.length;i++){
      var dest = btns[i].getAttribute('data-agoda');
      btns[i].href = AFF_AGODA_CJ ? AFF_AGODA_CJ + '?url=' + encodeURIComponent(dest) : dest;
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', apply); else apply();
})();
