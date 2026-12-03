(function(){
var CSS='#hojarec{display:none}.btn-rp{margin-left:6px}'+
'@media print{body.pr-rec>*:not(#hojarec){display:none!important}body.pr-rec>#hojarec{display:block!important;font-family:system-ui,"Segoe UI",Roboto,Arial,sans-serif;color:#111;font-size:10pt;line-height:1.4}'+
'#hojarec h1{font:700 17pt Georgia,serif;margin:0 0 2pt;color:#0f2a5c}#hojarec .rp-s{margin:0 0 8pt;color:#555;font-size:9pt;border-bottom:2px solid #1d4ed8;padding-bottom:4pt}'+
'#hojarec details.receta{display:flow-root;break-inside:auto;margin:0 0 10pt;padding:0 0 8pt;border:0;border-bottom:1px solid #ccc;border-radius:0;background:none;box-shadow:none}#hojarec summary,#hojarec h4{break-after:avoid}#hojarec li{break-inside:avoid}'+
'#hojarec summary{list-style:none;font:700 13pt Georgia,serif;color:#0f2a5c;margin:0 0 3pt}#hojarec summary::-webkit-details-marker{display:none}'+
'#hojarec .rfoto{float:right;width:64mm;margin:0 0 4pt 10pt}#hojarec .rfoto img{width:64mm;height:44mm;object-fit:cover;border-radius:3pt;display:block}#hojarec figcaption{font-size:6.5pt;color:#666;margin-top:1pt}#hojarec figcaption a{color:#666;text-decoration:none}'+
'#hojarec .meta{margin:1pt 0;font-size:8.5pt;color:#444}#hojarec h4{margin:5pt 0 2pt;font-size:9.5pt;text-transform:uppercase;color:#1d4ed8}#hojarec ul,#hojarec ol{margin:0;padding-left:16pt}#hojarec li{margin:0 0 1pt}}';
var st=document.createElement('style');st.textContent=CSS;document.head.appendChild(st);
function clean(){var b=document.body;b.classList.remove('pr-rec');var h=document.getElementById('hojarec');if(h)h.remove()}
function go(){
var src=[].slice.call(document.querySelectorAll('#panel-recetas details.receta'));
if(!src.length){alert('Primero genera el menú de la semana.');return}
clean();
var h=document.createElement('div');h.id='hojarec';
h.innerHTML='<h1>Recetas de la semana</h1><p class="rp-s">Cantidades ajustadas a vuestra mesa · Fotos ilustrativas: Wikimedia Commons · Aulabrava · aulabrava-lab.github.io/menu</p>';
src.forEach(function(d){var c=d.cloneNode(true);c.removeAttribute('id');c.setAttribute('open','');
[].forEach.call(c.querySelectorAll('img'),function(i){i.removeAttribute('loading');i.setAttribute('loading','eager');i.onerror=null});
h.appendChild(c)});
document.body.appendChild(h);
var t0=Date.now(),R={};
(function w(){
var imgs=[].slice.call(h.querySelectorAll('img'));
imgs.forEach(function(i){if(i.complete&&!i.naturalWidth){if(!R[i.src]){R[i.src]=1;var s=i.src;i.src='';i.src=s}else{var f=i.closest('figure');f&&f.remove()}}});
var pend=[].some.call(h.querySelectorAll('img'),function(i){return !(i.complete&&i.naturalWidth)});
if(pend&&Date.now()-t0<12e3){setTimeout(w,300);return}
[].forEach.call(h.querySelectorAll('img'),function(i){if(!i.naturalWidth){var f=i.closest('figure');f&&f.remove()}});
document.body.classList.add('pr-rec');window.__sk=1;
try{window.print()}finally{window.__sk=0;setTimeout(function(){if(!window.__keep)clean()},500)}
})()}
window.imprimirRecetas=go;
window.addEventListener('afterprint',function(){if(!window.__keep)clean()});
function inj(){[].forEach.call(document.querySelectorAll('button'),function(b){
if(/^Imprimir \/ PDF/.test(b.textContent)&&!(b.nextSibling&&b.nextSibling.className&&/btn-rp/.test(b.nextSibling.className))){
var n=document.createElement('button');n.type='button';n.className='btn sm sec btn-rp';n.textContent='Imprimir recetas (con fotos)';n.onclick=go;b.parentNode.insertBefore(n,b.nextSibling)}})}
new MutationObserver(inj).observe(document.body,{childList:true,subtree:true});inj();
})();
