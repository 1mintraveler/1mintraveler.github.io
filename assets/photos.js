/* 장소 사진: 작은 사진을 누르면 크게 (.ph > button.pt + figure.pb) */
document.querySelectorAll('.ph').forEach(function(li){var b=li.querySelector('.pt'),f=li.querySelector('.pb'),i=f.querySelector('img');
function t(o){if(o&&!i.src)i.src=i.dataset.src;f.hidden=!o;li.classList.toggle('open',o);b.setAttribute('aria-expanded',o)}
b.onclick=function(){t(true)};f.onclick=function(){t(false)}});
