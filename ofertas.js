const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const money=n=>'L '+Number(n).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});
const norm=s=>String(s??'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();

let products=[];
const highest=p=>Math.max(...p.offers.map(o=>o.price));
(async()=>{try{const r=await fetch('catalog.json?v=20261128-offers');if(!r.ok)throw Error();const data=await r.json();products=data.products;if(typeof renderSuperDeals==='function')renderSuperDeals()}catch{document.querySelector('#gapMode').disabled=true;document.querySelector('#gapMode').title='No pudimos cargar las comparaciones. Recarga para volver a intentar.'}})();
