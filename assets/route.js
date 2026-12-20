/* 1분여행 동선 지도 (Leaflet + OpenStreetMap) */
(function(){
  function init(){
    var el=document.getElementById('rmap'); if(!el||!window.L) return;
    var r=JSON.parse(el.getAttribute('data-route'));
    var map=L.map(el,{scrollWheelZoom:false,zoomControl:true,attributionControl:true});
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:18,attribution:'© OpenStreetMap'}).addTo(map);
    var pts=r.stops.map(function(s){return [s[1],s[2]];});
    var style={walk:{color:'#ef7229',weight:5,dashArray:'2 9',lineCap:'round'},transit:{color:'#1b2a44',weight:4},car:{color:'#7b8ca3',weight:4},boat:{color:'#1f8fbf',weight:4,dashArray:'10 8'},rope:{color:'#e5483b',weight:4,dashArray:'10 8'}};
    for(var i=0;i<r.stops.length-1;i++){
      L.polyline([pts[i],pts[i+1]],style[r.stops[i][4]]||style.tram).addTo(map);
    }
    r.stops.forEach(function(s,i){
      var ic=L.divIcon({className:'rnum',html:'<b>'+(i+1)+'</b>',iconSize:[32,32],iconAnchor:[16,16]});
      L.marker([s[1],s[2]],{icon:ic,zIndexOffset:1000-i}).addTo(map).bindTooltip((i+1)+'. '+s[0],{direction:'top',offset:[0,-16]});
    });
    var b=L.latLngBounds(pts);map.fitBounds(b,{padding:[34,34]});
    setTimeout(function(){map.invalidateSize();map.fitBounds(b,{padding:[34,34]});},250);
  }
  if(document.readyState==='complete') init(); else window.addEventListener('load',init);
})();
