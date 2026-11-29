import json, urllib.request, re, html, datetime, os, unicodedata, collections
KEY = "ec8566a2-997e-42ec-95de-10b1a513db5e"
SITE = "https://aulabrava-lab.github.io"
API = "https://www.infosubvenciones.es/bdnstrans/api/convocatorias/busqueda?page=%d&pageSize=100&order=fechaRecepcion&direccion=desc&vpd=GE"
OFFICIAL = "https://www.infosubvenciones.es/bdnstrans/GE/es/convocatoria/%s"
rows = []
for p in range(12):
    try:
        rows += json.load(urllib.request.urlopen(API % p, timeout=40))["content"]
    except Exception as e:
        print("api error", p, e); break
if not rows:
    raise SystemExit("no data, keeping previous site")
def clean(s): return re.sub(r"\s+", " ", (s or "").replace("\xa0", " ")).strip()
def slug(s):
    s = unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:60] or "x"
SECT = {
 "Hostelería y turismo": r"hostel|turism|restaurac|aloja|bar\b",
 "Comercio": r"comerc|tienda|minorista|mercado",
 "Agricultura y ganadería": r"agr[ií]col|agrari|ganad|rural|pesca|forestal",
 "Industria": r"industri|manufactur|fabric",
 "Digitalización e innovación": r"digital|innovaci|tecnolog|i\+d|ciberseg",
 "Empleo y autónomos": r"aut[oó]nom|emprend|contrataci|empleo|microempresa|contrato",
 "Energía y sostenibilidad": r"energ|renovable|eficiencia|sostenib|solar|residuos",
 "Formación": r"formaci[oó]n|capacitaci",
}
BIZ = re.compile(r"aut[oó]nom|pyme|microempresa|empresa|emprend|comerc|hostel|digitaliz|turism|industri|agr[ií]col|agrari|ganad|innovaci|energ|contrataci|empleo|inversi", re.I)
today = datetime.date.today()
items = []
for r in rows:
    d = clean(r["descripcion"])
    if not d: continue
    sec = [k for k, rx in SECT.items() if re.search(rx, d, re.I)]
    items.append(dict(n=r["numeroConvocatoria"], d=d, f=r["fechaRecepcion"], l1=r["nivel1"], l2=clean(r["nivel2"]) or clean(r["nivel1"]), l3=clean(r["nivel3"]), sec=sec, biz=bool(BIZ.search(d))))
biz = [i for i in items if i["biz"]]
CSS = """*{box-sizing:border-box}body{font-family:Inter,Segoe UI,Arial,sans-serif;margin:0;color:#14213d;line-height:1.55;background:#fff}a{color:#0b7a4b}.w{max-width:980px;margin:0 auto;padding:0 20px}
nav{border-bottom:1px solid #e5ebe8;background:#fff;position:sticky;top:0;z-index:5}nav .w{display:flex;justify-content:space-between;align-items:center;padding:14px 20px}nav b{font-size:1.1rem;color:#0b7a4b}nav a.b{padding:8px 14px}
.hero{background:linear-gradient(135deg,#0b7a4b,#0f5132);color:#fff;padding:56px 0}.hero h1{font-size:2.2rem;line-height:1.2;margin:0 0 12px}.hero p{font-size:1.1rem;max-width:640px;opacity:.95}
.b{display:inline-block;background:#ffc83d;color:#14213d!important;padding:12px 22px;border-radius:10px;font-weight:700;text-decoration:none;border:0;cursor:pointer;font-size:1rem}.b.o{background:#fff;border:2px solid #0b7a4b;color:#0b7a4b!important}
section{padding:40px 0}h2{font-size:1.6rem;margin:0 0 16px}.g{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:16px}.c{background:#f3f8f5;border-radius:14px;padding:20px}.c h3{margin:0 0 6px}
.p{border:2px solid #dde8e2;border-radius:16px;padding:22px;background:#fff}.p.h{border-color:#0b7a4b;box-shadow:0 6px 24px rgba(11,122,75,.15)}.pr{font-size:2rem;font-weight:800;margin:6px 0}.pr small{font-size:.9rem;font-weight:400;color:#556}
.p ul{padding-left:18px;margin:10px 0 16px}.tag{display:inline-block;background:#ffc83d;color:#14213d;font-size:.75rem;font-weight:700;border-radius:20px;padding:2px 10px}
form{display:grid;gap:10px;max-width:520px}input,select,textarea{padding:12px;border:1px solid #c9d6cf;border-radius:10px;font-size:1rem;width:100%;font-family:inherit}label.k{font-size:.85rem;color:#556}
.ls{list-style:none;padding:0;margin:0}.ls li{padding:14px 0;border-bottom:1px solid #e5ebe8}.ls small{color:#667}.st{display:flex;gap:24px;flex-wrap:wrap}.st div{background:#fff;color:#14213d;border-radius:12px;padding:12px 18px}.st b{font-size:1.5rem;display:block}
footer{background:#0f2f22;color:#cfe3d8;padding:30px 0;font-size:.85rem}footer a{color:#fff}.bd{background:#fff8e1;border:1px solid #ffe08a;border-radius:10px;padding:12px;font-size:.9rem}"""
def head(title, desc, canon):
    return f'<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}"><link rel="canonical" href="{SITE}/{canon}"><style>{CSS}</style></head><body><nav><div class="w"><b>Radar de ayudas</b><a class="b" href="{SITE}/#alerta">Alerta gratis</a></div></nav>'
def formblock(fid, plan="Alerta semanal gratis", extra=""):
    secs = "".join(f'<option>{s}</option>' for s in SECT)
    return f'''<form action="https://api.web3forms.com/submit" method="POST" id="{fid}"><input type="hidden" name="access_key" value="{KEY}"><input type="hidden" name="subject" value="Radar de ayudas: {plan}"><input type="hidden" name="plan" value="{plan}"><input type="checkbox" name="botcheck" style="display:none">{extra}
<input type="email" name="email" placeholder="Tu email" required><input name="provincia" placeholder="Provincia (ej. Alicante)" required><select name="sector" required><option value="">Tu sector</option>{secs}<option>Otro</option></select>
<label class="k"><input type="checkbox" required style="width:auto"> Acepto recibir este servicio por email y la <a href="{SITE}/privacidad.html">política de privacidad</a>. Puedes darte de baja cuando quieras.</label><button class="b" type="submit">{ "Apuntarme" if "gratis" in plan else "Entrar en la lista de espera" }</button></form>'''
def li(i):
    return f'<li><b><a href="{SITE}/a/{i["n"]}.html">{html.escape(i["d"][:180])}</a></b><br><small>{html.escape(i["l2"])} · publicada {i["f"]}</small></li>'
foot = f'<footer><div class="w"><p>Radar de ayudas es un servicio informativo independiente. Los datos proceden de la Base de Datos Nacional de Subvenciones (<a href="https://www.infosubvenciones.es">infosubvenciones.es</a>). No es una web oficial ni tramitamos ayudas: comprueba siempre las bases en el enlace oficial antes de solicitar.</p><p>Más herramientas: <a href="{SITE}/licitaciones/">Radar de licitaciones</a> · <a href="{SITE}/suscripciones/">Detector de suscripciones</a> · <a href="{SITE}/navidad/">Felicitación de Navidad</a> · <a href="{SITE}/reyes/">Carta a los Reyes</a> · <a href="{SITE}/amigo-invisible/">Amigo invisible</a> · <a href="{SITE}/nochevieja/">Juego de las 12 uvas</a></p><p><a href="{SITE}/privacidad.html">Privacidad</a> · Actualizado {today.isoformat()}</p></div></footer><script data-goatcounter="https://aulabrava.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script></body></html>'
def write(path, content):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    open(path, "w", encoding="utf-8").write(content)
pages = ["index.html", "privacidad.html"]
terr = collections.defaultdict(list)
for i in biz:
    if i["l1"] == "ESTADO": terr["Toda España (Estado)"].append(i)
    elif i["l1"] == "AUTONOMICA": terr[i["l2"].title()].append(i)
    elif i["l1"] == "LOCAL": terr["Ayuntamientos, diputaciones y cabildos"].append(i)
sectp = collections.defaultdict(list)
for i in biz:
    for s in i["sec"]: sectp[s].append(i)
# index
nbiz = len(biz); nrows = len(items)
terrlinks = "".join(f'<li><a href="{SITE}/t/{slug(k)}.html">{html.escape(k)}</a> <small>({len(v)} ayudas recientes)</small></li>' for k, v in sorted(terr.items(), key=lambda kv: -len(kv[1])))
sectlinks = "".join(f'<li><a href="{SITE}/s/{slug(k)}.html">{html.escape(k)}</a> <small>({len(v)})</small></li>' for k, v in sorted(sectp.items(), key=lambda kv: -len(kv[1])))
latest = "".join(li(i) for i in biz[:12])
idx = head("Radar de ayudas para pymes y autónomos | Alertas de subvenciones", "Te avisamos de las subvenciones nuevas para tu negocio, por provincia y sector. Alerta semanal gratis.", "") + f'''
<div class="hero"><div class="w"><h1>No pierdas ninguna ayuda para tu negocio</h1><p>Cada día salen decenas de convocatorias de subvenciones. Nosotros las leemos y te avisamos solo de las que encajan con tu provincia y tu sector.</p><p><a class="b" href="#alerta">Quiero la alerta semanal gratis</a> &nbsp; <a class="b o" href="#planes">Ver planes</a></p>
<div class="st"><div><b>{nrows}</b>convocatorias revisadas</div><div><b>{nbiz}</b>relevantes para empresas</div><div><b>{today.strftime("%d/%m/%Y")}</b>última actualización</div></div></div></div>
<section><div class="w"><h2>Cómo funciona</h2><div class="g"><div class="c"><h3>1. Nos dices tu perfil</h3><p>Provincia y sector. Un minuto, solo tu email.</p></div><div class="c"><h3>2. Leemos la BDNS por ti</h3><p>Revisamos la Base de Datos Nacional de Subvenciones, la fuente oficial.</p></div><div class="c"><h3>3. Te avisamos</h3><p>Un correo con las ayudas nuevas que encajan, con plazo y enlace oficial.</p></div></div></div></section>
<section style="background:#f7faf8"><div class="w" id="alerta"><h2>Alerta semanal gratis</h2><p>Un email por semana con las ayudas nuevas de tu provincia y sector. Sin coste.</p>{formblock("f1")}</div></section>
<section id="planes"><div class="w"><h2>Planes</h2><p class="bd">Estamos empezando. Los planes de pago abren en cuanto haya suficiente lista de espera: apuntarte ahora <b>no te cuesta nada ni te compromete</b>, y los primeros apuntados tendrán precio de lanzamiento.</p><br>
<div class="g"><div class="p"><h3>Gratis</h3><div class="pr">0 €</div><ul><li>Resumen semanal por email</li><li>Tu provincia y tu sector</li><li>Enlace oficial a cada ayuda</li></ul><a class="b o" href="#alerta">Empezar gratis</a></div>
<div class="p h"><span class="tag">Preventa</span><h3>Alerta diaria</h3><div class="pr">9 €<small> /mes (precio de lanzamiento)</small></div><ul><li>Aviso el mismo día que sale una ayuda</li><li>Filtro a medida: tamaño, actividad, importe</li><li>Recordatorio antes de que cierre el plazo</li></ul><a class="b" href="#espera">Suscribirme (lista de espera)</a></div>
<div class="p"><h3>Informe a medida</h3><div class="pr">29 €<small> pago único (precio de lanzamiento)</small></div><ul><li>Informe de las ayudas abiertas para tu negocio</li><li>Requisitos y plazos explicados en claro</li><li>Entrega por email en 3 días</li></ul><a class="b o" href="#espera">Reservar informe</a></div></div></div></section>
<section style="background:#f7faf8"><div class="w" id="espera"><h2>Lista de espera de los planes de pago</h2><p>Déjanos tu email y te escribimos cuando abra el plan. No se cobra nada ahora.</p>{formblock("f2", "Lista de espera: alerta diaria o informe", '<select name="interes" required><option value="">Me interesa</option><option>Alerta diaria (9 €/mes)</option><option>Informe a medida (29 €)</option><option>Las dos cosas</option></select>')}</div></section>
<section><div class="w"><h2>Últimas ayudas para empresas</h2><ul class="ls">{latest}</ul></div></section>
<section style="background:#f7faf8"><div class="w"><div class="g"><div><h2>Por comunidad</h2><ul class="ls">{terrlinks}</ul></div><div><h2>Por sector</h2><ul class="ls">{sectlinks}</ul></div></div></div></section>
<section><div class="w"><h2>Qué puedes comprobar tú mismo</h2><p>Todavía no tenemos opiniones de clientes porque acabamos de empezar. Lo que sí puedes verificar: cada ayuda enlaza a su ficha oficial en infosubvenciones.es y nuestros datos se actualizan cada día de forma automática.</p></div></section>''' + foot
write("index.html", idx)
write("privacidad.html", head("Privacidad | Radar de ayudas", "Política de privacidad", "privacidad.html") + '<section><div class="w"><h2>Política de privacidad</h2><p><b>Responsable:</b> Radar de ayudas (Aulabrava Lab). <b>Contacto:</b> a través de los formularios de esta web.</p><p><b>Datos:</b> email, provincia, sector y, en la lista de espera, el plan que te interesa. <b>Finalidad:</b> enviarte las alertas de ayudas que pides y avisarte cuando abran los planes de pago. <b>Base legal:</b> tu consentimiento. <b>Conservación:</b> hasta que te des de baja. <b>Destinatarios:</b> el proveedor del formulario (Web3Forms) como encargado del tratamiento. <b>Derechos:</b> acceso, rectificación, supresión y oposición escribiendo desde el mismo email; reclamación ante la AEPD (aepd.es).</p><p>Cada correo incluirá un enlace o instrucción clara para darte de baja.</p></div></section>' + foot)
for k, v in terr.items():
    p = f"t/{slug(k)}.html"; pages.append(p)
    write(p, head(f"Ayudas y subvenciones para empresas: {k} | Radar de ayudas", f"Últimas convocatorias de ayudas para pymes y autónomos en {k}, de la BDNS.", p) + f'<section><div class="w"><h1>Ayudas para empresas: {html.escape(k)}</h1><p>{len(v)} convocatorias recientes para pymes y autónomos. Datos oficiales de la BDNS, actualizados cada día.</p><ul class="ls">{"".join(li(i) for i in v[:60])}</ul></div></section><section style="background:#f7faf8"><div class="w"><h2>Recibe las nuevas por email</h2>{formblock("f"+slug(k)[:8])}</div></section>' + foot)
for k, v in sectp.items():
    p = f"s/{slug(k)}.html"; pages.append(p)
    write(p, head(f"Ayudas y subvenciones para {k.lower()} | Radar de ayudas", f"Convocatorias recientes de ayudas para {k.lower()}.", p) + f'<section><div class="w"><h1>Ayudas para {html.escape(k.lower())}</h1><p>{len(v)} convocatorias recientes. Fuente: BDNS.</p><ul class="ls">{"".join(li(i) for i in v[:60])}</ul></div></section><section style="background:#f7faf8"><div class="w"><h2>Recibe las nuevas por email</h2>{formblock("g"+slug(k)[:8])}</div></section>' + foot)
for i in biz[:300]:
    p = f"a/{i['n']}.html"; pages.append(p)
    secs = ", ".join(i["sec"]) or "empresas en general"
    write(p, head(i["d"][:90] + " | Radar de ayudas", f"Convocatoria BDNS {i['n']}: {i['d'][:140]}", p) + f'<section><div class="w"><h1>{html.escape(i["d"])}</h1><p><b>Convocada por:</b> {html.escape(i["l2"])}{(" · "+html.escape(i["l3"])) if i["l3"] and i["l3"]!=i["l2"] else ""}<br><b>Publicada en la BDNS:</b> {i["f"]}<br><b>Sector:</b> {html.escape(secs)}<br><b>Nº de convocatoria:</b> {i["n"]}</p><p><a class="b" href="{OFFICIAL % i["n"]}" rel="nofollow noopener" target="_blank">Ver bases oficiales y plazo</a></p><p class="bd">Resumen automático a partir de los datos públicos de la BDNS. El plazo, los requisitos y la cuantía están en las bases oficiales: léelas antes de solicitar.</p></div></section><section style="background:#f7faf8"><div class="w"><h2>¿Te avisamos de ayudas parecidas?</h2>{formblock("a"+i["n"])}</div></section>' + foot)
urls = "".join(f"<url><loc>{SITE}/{p if p!='index.html' else ''}</loc></url>" for p in pages)
urls += "".join(f"<url><loc>{SITE}/{p}/</loc></url>" for p in ["navidad","reyes","amigo-invisible","nochevieja","mi-ano","adviento","papa-noel","cuenta-atras","bingo-navidad","felicitacion-empresa","presupuesto-navidad","reto-ahorro-52-semanas","compra-navidad","menu-navidad","suscripciones","licitaciones"])
write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\nSitemap: {SITE}/licitaciones/sitemap.xml\n")
print("ok", len(pages), "pages", nrows, nbiz)
