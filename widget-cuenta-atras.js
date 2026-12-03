/* Widget cuenta atrás - Aulabrava. Sin dependencias, sin cookies.
   Uso: <div data-cuenta-atras="2027-01-06T00:00" data-nombre="Reyes"></div>
        <script src="/widget-cuenta-atras.js" defer></script>
   La hora se interpreta siempre en horario de Madrid (Europe/Madrid). */
(function(){
'use strict';
var TZ='Europe/Madrid';
var fmt;
try{fmt=new Intl.DateTimeFormat('en-GB',{timeZone:TZ,hourCycle:'h23',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit'})}catch(e){fmt=null}
function madridParts(ms){
  var o={};fmt.formatToParts(new Date(ms)).forEach(function(p){o[p.type]=+p.value});
  return Date.UTC(o.year,o.month-1,o.day,o.hour%24,o.minute,o.second);
}
function madridToMs(str){
  var m=/^(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2}))?/.exec(str||'');
  if(!m)return NaN;
  var wall=Date.UTC(+m[1],+m[2]-1,+m[3],+(m[4]||0),+(m[5]||0),0);
  if(!fmt)return wall-3600e3; /* respaldo: CET */
  var g=wall;
  for(var i=0;i<3;i++){g=wall-(madridParts(g)-g)}
  return g;
}
function css(){
  if(document.getElementById('cab-css'))return;
  var s=document.createElement('style');s.id='cab-css';
  s.textContent='.cab{box-sizing:border-box;max-width:680px;margin:14px 0 18px;padding:14px 16px 16px;border-radius:18px;background:rgba(255,255,255,.08);border:1px solid rgba(255,217,138,.45);text-align:center;color:#fff;font-family:Inter,"Segoe UI",Arial,sans-serif;line-height:1.3}'+
  '.cab *{box-sizing:border-box}'+
  '.cab-t{font-size:.95rem;color:#c7d4f5;margin:0 0 8px}.cab-t b{color:#ffd98a;font-weight:700}'+
  '.cab-g{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:0}'+
  '.cab-c{background:rgba(7,18,42,.55);border-radius:12px;padding:8px 2px}'+
  '.cab-c b{display:block;font-family:"Gochi Hand",Inter,sans-serif;font-weight:400;font-size:2.3rem;line-height:1.05;color:#ffd98a;font-variant-numeric:tabular-nums}'+
  '.cab-c span{font-size:.72rem;letter-spacing:.06em;text-transform:uppercase;color:#c7d4f5}'+
  '.cab-done{font-family:"Gochi Hand",Inter,sans-serif;font-size:1.8rem;color:#ffd98a;margin:6px 0}'+
  '.cab-b{display:inline-block;margin-top:12px;background:#ffc83d;color:#14213d;border-radius:12px;padding:11px 18px;font-weight:700;font-size:.95rem;text-decoration:none;font-family:inherit}'+
  '.cab-b:hover{filter:brightness(1.07)}.cab-b:focus-visible{outline:3px solid #fff;outline-offset:2px}'+
  '@media(max-width:380px){.cab-c b{font-size:1.9rem}}';
  document.head.appendChild(s);
}
function pagina(el){
  var p=el.getAttribute('data-pagina');
  if(!p){p=(location.pathname.split('/').filter(Boolean)[0]||'inicio')}
  return p.toLowerCase().replace(/[^a-z0-9-]/g,'-').slice(0,40);
}
function medir(nombre){
  /* GoatCounter (sin cookies). Espera a que cargue su script, máximo ~6 s. */
  var n=0;(function t(){
    if(window.goatcounter&&window.goatcounter.count){window.goatcounter.count({path:nombre,title:nombre,event:true});return}
    if(++n<30)setTimeout(t,200);
  })();
}
function pad(n){return n<10?'0'+n:''+n}
function init(el){
  if(el.getAttribute('data-cab-ok'))return;el.setAttribute('data-cab-ok','1');
  var f=el.getAttribute('data-cuenta-atras'),ms=madridToMs(f);
  if(isNaN(ms))return;
  var nombre=el.getAttribute('data-nombre')||'tu evento',pg=pagina(el);
  var fechaISO=f.slice(0,10),hora=f.length>=16?f.slice(11,16):'';
  el.className=(el.className?el.className+' ':'')+'cab';
  el.setAttribute('role','timer');
  el.innerHTML='<p class="cab-t"></p><div class="cab-g"><div class="cab-c"><b data-u="d">0</b><span>días</span></div><div class="cab-c"><b data-u="h">00</b><span>horas</span></div><div class="cab-c"><b data-u="m">00</b><span>minutos</span></div><div class="cab-c"><b data-u="s">00</b><span>segundos</span></div></div><a class="cab-b">Crea el tuyo</a>';
  var t=el.querySelector('.cab-t'),g=el.querySelector('.cab-g'),a=el.querySelector('.cab-b');
  t.innerHTML='Faltan para <b></b> (hora de Madrid)';t.querySelector('b').textContent=nombre;
  var q='?evento='+encodeURIComponent(nombre)+'&fecha='+encodeURIComponent(fechaISO)+(hora?'&t='+hora:'')+'&utm=widget-'+pg+'&utm_campaign=widget-'+pg+'&utm_source=widget';
  a.href='/contador/'+q;
  a.addEventListener('click',function(){medir('widget-click-crea-el-tuyo-'+pg)});
  var u={};['d','h','m','s'].forEach(function(k){u[k]=el.querySelector('[data-u="'+k+'"]')});
  function tick(){
    var d=ms-Date.now();
    if(d<=0){
      g.style.display='none';t.innerHTML='<span class="cab-done"></span>';
      t.firstChild.textContent='¡Ya es '+nombre+'!';return false}
    u.d.textContent=Math.floor(d/864e5);
    u.h.textContent=pad(Math.floor(d/36e5)%24);
    u.m.textContent=pad(Math.floor(d/6e4)%60);
    u.s.textContent=pad(Math.floor(d/1e3)%60);
    return true;
  }
  css();
  if(tick()){var iv=setInterval(function(){if(!tick())clearInterval(iv)},1000)}
  medir('widget-carga-'+pg);
}
function todo(){css();var l=document.querySelectorAll('[data-cuenta-atras]');for(var i=0;i<l.length;i++)init(l[i])}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',todo);else todo();
})();
