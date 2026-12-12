/* 1분여행 동선 지도 (Leaflet + OpenStreetMap) */
(function(){
  function init(){
    var el=document.getElementById('rmap'); if(!el||!window.L) return;
    var r=JSON.parse(el.getAttribute('data-route'));
    var map=L.map(el,{scrollWheelZoom:false,zoomControl:true,attributionControl:true});
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:18,attribution:'© OpenStreetMap'}).addTo(map);
    var pts=r.stops.map(function(s){return [s[1],s[2]];});
    var style={walk:{color:'#ef7229',weight:5,dashArray:'2 9',lineCap:'round'},tram:{color:'#1b2a44',weight:4},rope:{color:'#e5483b',weight:4,dashArray:'10 8'}};
    for(var i=0;i<r.stops.length-1;i++){
      L.polyline([pts[i],pts[i+1]],style[r.stops[i][4]]||style.tram).addTo(map);
    }
    r.stops.forEach(function(s,i){
      var ic=L.divIcon({className:'rnum',html:'<b>'+(i+1)+'</b>',iconSize:[26,26],iconAnchor:[13,13]});
      L.marker([s[1],s[2]],{icon:ic}).addTo(map).bindTooltip((i+1)+'. '+s[0],{direction:'top',offset:[0,-14]});
    });
    map.fitBounds(L.latLngBounds(pts),{padding:[28,28]});
  }
  if(document.readyState==='complete') init(); else window.addEventListener('load',init);
})();
