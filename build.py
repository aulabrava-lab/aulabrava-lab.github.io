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
import time
CACHE = "ayudas_cache.json"
try: cache = json.load(open(CACHE))
except Exception: cache = {}
def detail(n):
    req = urllib.request.Request("https://www.infosubvenciones.es/bdnstrans/api/convocatorias?vpd=GE&numConv=" + n, headers={"User-Agent": "Mozilla/5.0 (compatible; RadarAyudas/1.0; +https://aulabrava-lab.github.io)"})
    return json.load(urllib.request.urlopen(req, timeout=30))
fetched = 0
for i in biz[:300]:
    if i["n"] in cache: continue
    if fetched >= int(os.environ.get("FETCHMAX", "300")): break
    fetched += 1
    try:
        d = detail(i["n"])
        cache[i["n"]] = dict(prov=[r["descripcion"].split(" - ", 1)[1] for r in d.get("regiones", []) if re.match(r"ES\d{3} - ", r.get("descripcion", ""))], sec=[x["descripcion"] for x in d.get("sectores", [])], ben=[x["descripcion"] for x in d.get("tiposBeneficiarios", [])], fin=d.get("fechaFinSolicitud") or "", pres=d.get("presupuestoTotal") or 0, ab=bool(d.get("abierto")), tipo=d.get("tipoConvocatoria") or "")
    except Exception as e:
        print("detail err", i["n"], e)
    time.sleep(0.3)
keep = set(i["n"] for i in items)
cache = {k: v for k, v in cache.items() if k in keep}
json.dump(cache, open(CACHE, "w"))
for i in items: i["x"] = cache.get(i["n"])
# Solo convocatorias reales: concurrencia competitiva, con plazo de solicitud conocido y no vencido; sin convenios ni subvenciones nominativas (decision 06/12).
NOREAL = re.compile(r"convenio|nominativ", re.I)
def real(i):
    x = i.get("x")
    return bool(x) and "Concurrencia" in (x.get("tipo") or "") and bool(x.get("fin")) and x["fin"] >= today.isoformat() and not NOREAL.search(i["d"])
NOEST = re.compile(r"\bbecas?\b|ayudas? al estudio|estudiantes|alumnado|matr[ií]cula|universitari", re.I)
def ben_emp(i):
    return any(("EMPRESA" in b.upper() or "PYME" in b.upper() or ("DESARROLLAN ACTIVIDAD" in b.upper() and "NO DESARROLLAN" not in b.upper()) or "AUT" in b.upper() and "NOMO" in b.upper()) for b in i["x"].get("ben", []))
def gallego(d): return bool(re.search(r"\b(pola|polo|polas|polos|do|da|das|subvenci[oó]ns|axudas|conv[oó]c(a|anse)n?)\b", d, re.I)) and not re.search(r"\b(la que|por la)\b", d, re.I)
def dfin(f): return f"{f[8:10]}/{f[5:7]}/{f[0:4]}" if f else "ver bases"
def trunc(d, n):
    if len(d) <= n: return d
    c = d[:n]
    c = c[:c.rfind(" ")] if d[n] != " " and " " in c else c
    return c.rstrip(" ,;:.-") + "…"
def selecc(L):
    L = [i for i in L if real(i) and ben_emp(i) and not NOEST.search(i["d"])]
    L.sort(key=lambda i: (gallego(i["d"]), i["n"]))
    seen = set(); out = []
    for i in L:
        k1 = (i["l3"] or i["l2"], i["x"]["fin"], tuple(sorted(i["x"].get("sec", []))))
        k2 = (i["l3"] or i["l2"], re.sub(r"\W+", " ", i["d"].lower()).strip())
        if k1 in seen or k2 in seen: continue
        seen.add(k1); seen.add(k2); out.append(i)
    out.sort(key=lambda i: (i["x"]["fin"], i["n"]))
    return out
items = selecc(items)
_ok = set(i["n"] for i in items)
biz = [i for i in biz if i["n"] in _ok]
biz.sort(key=lambda i: (i["x"]["fin"], i["n"]))
PROVS = ["A Coruña", "Albacete", "Alicante / Alacant", "Almería", "Araba/Álava", "Asturias", "Badajoz", "Barcelona", "Bizkaia", "Burgos", "Cantabria", "Castellón / Castelló", "Ceuta", "Ciudad Real", "Cuenca", "Cáceres", "Cádiz", "Córdoba", "Eivissa y Formentera", "El Hierro", "Fuerteventura", "Gipuzkoa", "Girona", "Gran Canaria", "Granada", "Guadalajara", "Huelva", "Huesca", "Jaén", "La Gomera", "La Palma", "La Rioja", "Lanzarote", "León", "Lleida", "Lugo", "Madrid", "Mallorca", "Melilla", "Menorca", "Murcia", "Málaga", "Navarra", "Ourense", "Palencia", "Pontevedra", "Salamanca", "Segovia", "Sevilla", "Soria", "Tarragona", "Tenerife", "Teruel", "Toledo", "Valencia / València", "Valladolid", "Zamora", "Zaragoza", "Ávila"]
def eur(v): return (f"{v:,.0f} €".replace(",", ".")) if v else "importe no indicado"
def xinfo(i):
    x = i.get("x")
    if not x: return ""
    r = ""
    if x["prov"]: r += "<br><b>Ámbito:</b> " + html.escape(", ".join(x["prov"][:4]))
    if x["ben"]: r += "<br><b>Beneficiarios:</b> " + html.escape("; ".join(x["ben"][:3]).capitalize())
    r += "<br><b>Presupuesto total:</b> " + eur(x["pres"])
    r += "<br><b>Fin de solicitudes:</b> " + (x["fin"] or "ver bases oficiales")
    return r
CSS = """*{box-sizing:border-box}body{font-family:Inter,Segoe UI,Arial,sans-serif;margin:0;color:#14213d;line-height:1.55;background:#fff}a{color:#0b7a4b}.w{max-width:980px;margin:0 auto;padding:0 20px}
nav{border-bottom:1px solid #e5ebe8;background:#fff;position:sticky;top:0;z-index:5}nav .w{display:flex;justify-content:space-between;align-items:center;padding:14px 20px}nav b{font-size:1.1rem;color:#0b7a4b}nav a.b{padding:8px 14px}
.hero{background:linear-gradient(135deg,#0b7a4b,#0f5132);color:#fff;padding:56px 0}.hero h1{font-size:2.2rem;line-height:1.2;margin:0 0 12px}.hero p{font-size:1.1rem;max-width:640px;opacity:.95}
.b{display:inline-block;background:#ffc83d;color:#14213d!important;padding:12px 22px;border-radius:10px;font-weight:700;text-decoration:none;border:0;cursor:pointer;font-size:1rem}.b.o{background:#fff;border:2px solid #0b7a4b;color:#0b7a4b!important}
section{padding:40px 0}h2{font-size:1.6rem;margin:0 0 16px}.g{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:16px}.c{background:#f3f8f5;border-radius:14px;padding:20px}.c h3{margin:0 0 6px}
.p{border:2px solid #dde8e2;border-radius:16px;padding:22px;background:#fff}.p.h{border-color:#0b7a4b;box-shadow:0 6px 24px rgba(11,122,75,.15)}.pr{font-size:2rem;font-weight:800;margin:6px 0}.pr small{font-size:.9rem;font-weight:400;color:#556}
.p ul{padding-left:18px;margin:10px 0 16px}a:not(.b){display:inline-block;padding:11px 4px;min-height:44px;box-sizing:border-box}.b,button{min-height:44px}.tag{display:inline-block;background:#ffc83d;color:#14213d;font-size:.8rem;font-weight:700;border-radius:20px;padding:2px 10px}
form{display:grid;gap:10px;max-width:520px}input,select,textarea{padding:12px;border:1px solid #c9d6cf;border-radius:10px;font-size:1rem;width:100%;font-family:inherit}label.k{font-size:.85rem;color:#556}
.ls{list-style:none;padding:0;margin:0}.ls li{padding:14px 0;border-bottom:1px solid #e5ebe8}.ls small{color:#667}.st{display:flex;gap:24px;flex-wrap:wrap}.st div{background:#fff;color:#14213d;border-radius:12px;padding:12px 18px}.st b{font-size:1.5rem;display:block}
footer{background:#0f2f22;color:#cfe3d8;padding:30px 0;font-size:.85rem}footer a{color:#fff}.bd{background:#fff8e1;border:1px solid #ffe08a;border-radius:10px;padding:12px;font-size:.9rem}"""
def head(title, desc, canon):
    return f'<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}"><link rel="canonical" href="{SITE}/{canon}"><style>{CSS}</style></head><body><nav><div class="w"><b><a href="{SITE}/" style="color:inherit;text-decoration:none">Aulabrava</a> · Radar de ayudas</b><a class="b" href="{SITE}/ayudas/#alerta">Sobre la alerta</a></div></nav>'
PAUSA = True  # True = sin recogida de emails (decision 06/12). Poner False para reactivar los formularios.
def formblock(fid, plan="Lista de espera: alerta semanal gratis", extra=""):
    if PAUSA:
        return '<p class="bd"><b>Lista de espera en pausa.</b> De momento no recogemos emails ni enviamos avisos. Los datos de esta web se actualizan cada día.</p>'
    secs = "".join(f'<option>{s}</option>' for s in SECT)
    return f'''<form action="https://api.web3forms.com/submit" method="POST" id="{fid}"><input type="hidden" name="access_key" value="{KEY}"><input type="hidden" name="subject" value="Radar de ayudas: {plan}"><input type="hidden" name="plan" value="{plan}"><input type="checkbox" name="botcheck" style="display:none">{extra}
<input type="email" name="email" placeholder="Tu email" required><input name="provincia" placeholder="Provincia (ej. Alicante)" required><select name="sector" required><option value="">Tu sector</option>{secs}<option>Otro</option></select>
<label class="k"><input type="checkbox" required style="width:auto"> Acepto recibir este servicio por email y la <a href="{SITE}/privacidad.html">política de privacidad</a>. Puedes darte de baja cuando quieras.</label><button class="b" type="submit">{ "Apuntarme" if "gratis" in plan else "Entrar en la lista de espera" }</button></form>'''
def li(i):
    return f'<li><b><a href="{SITE}/a/{i["n"]}.html">{html.escape(trunc(i["d"], 180))}</a></b><br><small>{html.escape(i["l2"])} · <b>plazo hasta {dfin(i["x"]["fin"])}</b> · publicada {i["f"]}</small></li>'
foot = f'<footer><div class="w"><p>Radar de ayudas es un servicio informativo independiente. Origen de los datos: Intervención General de la Administración del Estado, Base de Datos Nacional de Subvenciones (<a href="https://www.infosubvenciones.es">infosubvenciones.es</a>). Datos descargados el {today.isoformat()}. Este servicio es independiente y no está respaldado por la IGAE. No es una web oficial ni tramitamos ayudas: comprueba siempre las bases en el enlace oficial antes de solicitar.</p><p>Más herramientas: <a href="{SITE}/licitaciones/">Radar de licitaciones</a> · <a href="{SITE}/suscripciones/">Detector de suscripciones</a> · <a href="{SITE}/navidad/">Felicitación de Navidad</a> · <a href="{SITE}/reyes/">Carta a los Reyes</a> · <a href="{SITE}/amigo-invisible/">Amigo invisible</a> · <a href="{SITE}/nochevieja/">Juego de las 12 uvas</a></p><p><a href="{SITE}/privacidad.html">Privacidad</a> · Actualizado {today.isoformat()}</p></div></footer><script data-goatcounter="https://aulabrava-marcos.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script></body></html>'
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
idx = head("Radar de ayudas para pymes y autónomos: lista de espera", "Te avisaremos de las subvenciones nuevas para tu negocio, por provincia y sector. Alerta semanal en pausa de momento.", "") + f'''
<div class="hero"><div class="w"><h1>No pierdas ninguna ayuda para tu negocio</h1><p>Puede que haya una ayuda abierta para tu negocio. Mira las convocatorias nuevas, con plazo y enlace oficial. Cada día salen decenas de convocatorias de subvenciones. Nosotros las leemos y te avisaremos solo de las que encajen con tu provincia y tu sector.</p><p><a class="b" href="#alerta">Sobre la alerta semanal</a> &nbsp; <a class="b o" href="#planes">Ver planes</a></p>
<div class="st"><div><b>{f"{nrows:,}".replace(",", ".")}</b>convocatorias con plazo de solicitud abierto</div><div><b>BDNS</b>fuente oficial del Estado</div><div><b>{today.strftime("%d/%m/%Y")}</b>actualizado a diario con la BDNS</div></div></div></div>
<section><div class="w"><h2>Cómo funciona</h2><div class="g"><div class="c"><h3>1. Nos dices tu perfil</h3><p>Provincia y sector. Un minuto, solo tu email.</p></div><div class="c"><h3>2. Leemos la BDNS por ti</h3><p>Revisamos la Base de Datos Nacional de Subvenciones, la fuente oficial.</p></div><div class="c"><h3>3. Te avisaremos (cuando empecemos)</h3><p>Un correo con las ayudas nuevas que encajen, con plazo y enlace oficial.</p></div></div></div></section>
<section style="background:#f7faf8"><div class="w" id="alerta"><h2>Alerta semanal: en pausa</h2><p>Todavía no enviamos alertas. La idea es un email por semana con las ayudas nuevas de tu provincia y sector, sin coste. De momento está en pausa.</p>{formblock("f1")}</div></section>
<section id="planes"><div class="w"><h2>Planes</h2><p class="bd">Estamos empezando. Los planes de pago abren en cuanto haya suficiente lista de espera: de momento no hay planes de pago abiertos ni se cobra nada.</p><br>
<div class="g"><div class="p"><span class="tag">Previsto, sin fecha</span><h3>Gratis</h3><div class="pr">0 €</div><ul><li>Resumen semanal por email (cuando empecemos)</li><li>Tu provincia y tu sector</li><li>Enlace oficial a cada ayuda</li></ul><a class="b o" href="#alerta">Más información</a></div>
<div class="p h"><span class="tag">Preventa, sin cobro</span><h3>Básico</h3><div class="pr">15 €<small> /mes (precio de lanzamiento)</small></div><ul><li>Aviso el mismo día que sale una ayuda</li><li>Filtro a medida: tamaño, actividad, importe</li><li>Recordatorio antes de que cierre el plazo</li></ul><a class="b" href="{SITE}/ayudas/pymes/">Ver plan Básico</a></div>
<div class="p"><h3>Profesional</h3><div class="pr">30 €<small> /mes (precio de lanzamiento)</small></div><ul><li>Informe de las ayudas abiertas para tu negocio</li><li>Requisitos y plazos explicados en claro</li><li>Entrega por email en 3 días</li></ul><a class="b o" href="{SITE}/ayudas/pymes/">Ver plan Profesional</a></div></div></div></section>
<section style="background:#f7faf8"><div class="w" id="espera"><h2>Planes de pago</h2><p>Sin fecha de apertura. No se cobra nada.</p>{formblock("f2", "Lista de espera: alerta diaria o informe", '<select name="interes" required><option value="">Me interesa</option><option>Básico (15 €/mes)</option><option>Profesional (30 €/mes)</option><option>Aún no lo sé</option></select>')}</div></section>
<section><div class="w"><h2>Últimas ayudas para empresas</h2><ul class="ls">{latest}</ul></div></section>
<section style="background:#f7faf8"><div class="w"><div class="g"><div><h2>Por comunidad</h2><ul class="ls">{terrlinks}</ul></div><div><h2>Por sector</h2><ul class="ls">{sectlinks}</ul></div></div></div></section>
<section class="faq"><div class="w"><h2>Preguntas frecuentes</h2>
<h3>¿De dónde salen estas ayudas?</h3>
<p>De la Base de Datos Nacional de Subvenciones (BDNS), la fuente oficial del Estado. Cada convocatoria enlaza a su ficha oficial en infosubvenciones.es.</p>
<h3>¿Cada cuánto se actualiza el listado?</h3>
<p>Cada día de forma automática, sin intervención manual. La fecha de la última actualización está visible en la portada.</p>
<h3>¿Apuntarme a la alerta me garantiza conseguir una ayuda?</h3>
<p>No. Cuando empecemos, te avisaremos de convocatorias que encajen con tu provincia y sector, pero la concesión depende de cada convocatoria. Las bases oficiales son las que mandan.</p>
</div></section>
<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{{"@type":"Question","name":"¿De dónde salen estas ayudas?","acceptedAnswer":{{"@type":"Answer","text":"De la Base de Datos Nacional de Subvenciones (BDNS), la fuente oficial del Estado. Cada convocatoria enlaza a su ficha oficial en infosubvenciones.es."}}}},{{"@type":"Question","name":"¿Cada cuánto se actualiza el listado?","acceptedAnswer":{{"@type":"Answer","text":"Cada día de forma automática, sin intervención manual. La fecha de la última actualización está visible en la portada."}}}},{{"@type":"Question","name":"¿Apuntarme a la alerta me garantiza conseguir una ayuda?","acceptedAnswer":{{"@type":"Answer","text":"No. Cuando empecemos, te avisaremos de convocatorias que encajen con tu provincia y sector, pero la concesión depende de cada convocatoria. Las bases oficiales son las que mandan."}}}}]}}
</script>
<section><div class="w"><h2>Qué puedes comprobar tú mismo</h2><p>Todavía no tenemos opiniones de clientes porque acabamos de empezar. Lo que sí puedes verificar: cada ayuda enlaza a su ficha oficial en infosubvenciones.es y nuestros datos se actualizan cada día de forma automática.</p></div></section>''' + foot
write("ayudas/index.html", idx.replace('canonical" href="%s/"' % SITE, 'canonical" href="%s/ayudas/"' % SITE))

CAT = json.loads('[["Radar de ayudas", "Subvenciones y ayudas para pymes y autónomos, por sector y provincia, con datos de la BDNS.", "ayudas/", "Negocio"], ["Radar de licitaciones", "Contratos públicos abiertos para pymes, por sector y provincia, con datos de TED.", "licitaciones/", "Negocio"], ["Detector de suscripciones", "Pega tu extracto y descubre qué pagas cada mes sin darte cuenta.", "suscripciones/", "Dinero"], ["Presupuesto de Navidad", "Calcula cuánto vas a gastar y reparte por persona.", "presupuesto-navidad/", "Dinero"], ["Reto de ahorro 52 semanas", "Tabla semanal para ahorrar sin notarlo.", "reto-ahorro-52-semanas/", "Dinero"], ["Compra de Navidad", "Lista de la compra navideña con total.", "compra-navidad/", "Dinero"], ["Felicitación de Navidad", "Crea y comparte tu felicitación.", "navidad/", "Navidad"], ["Felicitación para empresa", "Felicitación navideña para clientes y equipo.", "felicitacion-empresa/", "Navidad"], ["Carta a los Reyes Magos", "Escribe la carta con tu lista de regalos.", "reyes/", "Navidad"], ["Amigo invisible", "Sorteo sin trampa, sin registrarte.", "amigo-invisible/", "Navidad"], ["Menú de Navidad", "Planifica entrantes, platos y cantidades.", "menu-navidad/", "Navidad"], ["Mensaje de Papá Noel", "Un mensaje personalizado para los peques.", "papa-noel/", "Navidad"], ["Calendario de adviento", "Una sorpresa para cada día.", "adviento/", "Navidad"], ["Cuenta atrás", "Los días que faltan para Navidad.", "cuenta-atras/", "Navidad"], ["Bingo de Navidad", "Cartones para jugar en familia.", "bingo-navidad/", "Navidad"], ["Juego de las 12 uvas", "Prepárate para Nochevieja.", "nochevieja/", "Navidad"], ["Mi año", "Repasa tu año en una página.", "mi-ano/", "Navidad"]]')
CAT.insert(0, ["Oposiciones al Estado 2026-2027 (PDF)", "La convocatoria de las 14.373 plazas: cuerpos, requisitos, calendario y plan de estudio. 7 €. Código AULA30: -30% hasta el 13 dic.", "https://aulabrava.gumroad.com/l/mtrmn", "Tienda"])
CAT.insert(0, ["Lista de licitaciones adjudicadas (Excel)", "1.000 contratos adjudicados con comprador, ganador e importe. 15 €. Código AULA30: -30% hasta el 13 dic.", "https://aulabrava.gumroad.com/l/yaqacf", "Tienda"])
CAT.insert(0, ["Notas y media del curso (Excel)", "Calcula tu nota media y la que necesitas en el siguiente examen. 6 €. Código AULA30: -30% hasta el 13 dic.", "https://aulabrava.gumroad.com/l/wspgue", "Tienda"])
CAT.insert(0, ["Control de facturas y cobros (Excel)", "Emitidas, cobradas y pendientes, con aviso de vencidas. 9 €. Código AULA30: -30% hasta el 13 dic.", "https://aulabrava.gumroad.com/l/ecaabl", "Tienda"])
CAT.insert(0, ["Control trimestral del autónomo (Excel)", "IVA e IRPF trimestral de un vistazo. 12 €. Código AULA30: -30% hasta el 13 dic.", "https://aulabrava.gumroad.com/l/vvawa", "Tienda"])
CAT.insert(0, ["Pack docente: rúbricas, planificación y seguimiento (Excel + Word)", "Registro de evaluación con media, 3 rúbricas y plantilla de programación didáctica, editables. 9 €. Código AULA30: -30% hasta el 13 dic.", "https://aulabrava.gumroad.com/l/jujlrw", "Tienda"])
CAT.insert(0, ["PequeTareas: tareas de casa en juego (PDF)", "Pack imprimible de 24 páginas para que los peques completen las tareas de casa como un juego. Gratis (0 €+, paga lo que quieras).", "https://aulabrava.gumroad.com/l/pequetareas", "Tienda"])
CAT.insert(0, ["Guía SCORM para Moodle (PDF + Excel)", "Del diseño instruccional al curso publicado en Moodle: guía de 34 páginas y checklist de 63 tareas. 12 €. Código AULA30: -30% hasta el 13 dic.", "https://aulabrava.gumroad.com/l/guia-scorm-moodle-formadores", "Tienda"])
CAT.insert(0, ["Prueba tu idea contra 20 objeciones", "Las 20 dudas que suele poner un cliente, para ver qué huecos tiene tu idea antes de crear nada. Gratis, todo en tu navegador.", "prueba-tu-idea/", "Negocio"])
CAT.insert(0, ["Recetario de automatizaciones gratis", "4 recetas paso a paso para quitarte trabajo repetido: correos, plazos, facturas y agenda. Con límites reales de cada plan gratuito.", "recetario/", "Negocio"])
CAT.insert(0, ["La Renta para el resto de nosotros (PDF)", "Guía Renta 2026: borrador paso a paso, deducciones estatales y los 14 errores que cuestan dinero. Cada cifra con fuente oficial. 7 €. Código AULA30: -30% hasta el 13 dic.", "https://aulabrava.gumroad.com/l/renta2026", "Tienda"])
CAT.insert(0, ["Tus derechos al dejar un trabajo (PDF)", "Finiquito, despido, indemnización y paro, paso a paso, con el Estatuto de los Trabajadores y el SEPE. 9 €. Código AULA30: -30% hasta el 13 dic.", "https://aulabrava.gumroad.com/l/derechos-al-dejar-un-trabajo", "Tienda"])
CAT.insert(0, ["Calculadora cuota de autónomos 2026", "Tu tramo, tu base y tu cuota mensual con las tablas oficiales del RETA. Fórmulas a la vista y fuentes oficiales. Gratis.", "cuota-autonomos/", "Dinero"])
CAT.insert(0, ["Autónomo en España 2026: la guía completa (PDF)", "Alta paso a paso, cuota RETA por tramos, modelo 130, IVA y deducciones, con cifras oficiales de 2026. 7 €. Código AULA30: -30% hasta el 13 dic.", "https://aulabrava.gumroad.com/l/autonomo2026", "Tienda"])
CAT.insert(0, ["Calculadora de finiquito orientativa", "Días del mes, pagas extra y vacaciones pendientes al dejar un trabajo. Fórmulas a la vista y fuentes oficiales. Gratis.", "finiquito/", "Dinero"])
CAT.insert(0, ["Contador en directo", "Los días, horas y segundos que lleva tu momento, en vivo. Con celebración en cada hito. Gratis, sin registro.", "contador/", "Negocio"])
CAT.insert(0, ["Checklist gratis: por qué la IA no recomienda tu web", "12 comprobaciones para que Google y las IA lean y citen tu web. PDF gratis, sin registros.", "checklist-ia/", "Tienda"])
CAT.insert(0, ["Agenda de hábitos y gastos (PDF)", "Agenda imprimible para hábitos y gasto diario. 5 €. Código AULA30: -30% hasta el 13 dic.", "https://aulabrava.gumroad.com/l/agenda-habitos-gastos", "Tienda"])
CAT.insert(2, ["Planificador de oposiciones", "Calcula el ritmo semanal de estudio hasta tu examen.", "opositores/", "Estudio"])
CAT.insert(0, ["Propósitos de Año Nuevo 2027", "Lista imprimible y plan por meses para tus propósitos de 2027. Gratis, sin registro.", "propositos-2027/", "Navidad"])
CAT.insert(0, ["Plazos del autónomo 2027", "Modelos 303 y 130 y el resto de plazos trimestrales de 2027, fecha a fecha. Gratis.", "plazos-autonomo-2027/", "Dinero"])
CAT.insert(0, ["Kit de Navidad para tu IA (PDF gratis)", "Seis instrucciones para copiar en tu IA: misterio con pistas, felicitaciones, menú, regalos, trivial y brindis. Gratis (0 €+).", "https://aulabrava.gumroad.com/l/kitnavidad", "Tienda"])
CAT.insert(0, ["Cuaderno de Navidad con Pipo (6-12 años)", "Actividades de Navidad con el duende Pipo: letras, lógica y juegos, con soluciones. 4,49 €. Código LANZAMIENTO20: -20% hasta el 10 dic.", "https://aulabrava.gumroad.com/l/cuadernonavidad", "Tienda"])
CAT.insert(0, ["PACK COMPLETO Navidad (10 PDF)", "Los 6 productos de la línea en un solo ZIP: más de 200 páginas imprimibles. 14,99 €. Código LANZAMIENTO20: -20% hasta el 10 dic.", "https://aulabrava.gumroad.com/l/ogwpwn", "Tienda"])
_ni = next(k for k, c in enumerate(CAT) if c[3] == "Negocio")
for _c in reversed([
 ["Servicios y presupuesto para pymes", "Respuestas con IA a reseñas y WhatsApp, webs de una página, automatizaciones y plantillas. Pide presupuesto sin compromiso.", "servicios/", "Negocio"],
 ["Contéstalo: respuestas a reseñas y WhatsApp", "Respuestas listas para restaurantes, peluquerías, talleres y clínicas, con tu tono y sin perder tiempo.", "contestalo/", "Negocio"],
 ["Recursos gratis para tu día a día", "Calendarios 2027, limpieza semanal, menú aleatorio, calculadora de raciones e imprimibles de Navidad.", "recursos/", "Negocio"]]):
    CAT.insert(_ni, _c)
groups = {}
for n, d, u, g in CAT: groups.setdefault(g, []).append((n, d, u))
cards = "".join(f'<h2>{html.escape(g)}</h2><div class="cg">' + "".join(f'<a class="cd" href="{u if u.startswith("http") else SITE+"/"+u}"><b>{html.escape(n)}</b><span>{html.escape(d)}</span></a>' for n, d, u in v) + '</div>' for g, v in groups.items())
HCSS = "*{box-sizing:border-box}body{margin:0;background:#0f1115;color:#ece8df;font-family:Georgia,'Times New Roman',serif;line-height:1.6}.w{max-width:1000px;margin:0 auto;padding:0 22px}a{color:#e8c872}header{padding:72px 0 40px;border-bottom:1px solid #2a2d35}h1{font-size:clamp(38px,8vw,72px);line-height:1.05;margin:0 0 16px;font-weight:400;letter-spacing:-1px}header p{font-size:20px;color:#b9b4a8;max-width:620px}h2{font-weight:400;font-size:28px;margin:48px 0 16px;color:#e8c872;border-bottom:1px solid #2a2d35;padding-bottom:8px}.cg{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}.cd{display:block;border:1px solid #2a2d35;padding:18px;text-decoration:none;color:#ece8df;border-radius:4px;transition:.2s}.cd:hover{border-color:#e8c872;transform:translateY(-3px)}.cd b{display:block;font-size:19px;font-weight:400;margin-bottom:6px}.cd span{font:14px/1.4 Arial,sans-serif;color:#a8a396}footer{margin-top:64px;border-top:1px solid #2a2d35;padding:28px 0 40px;font:14px/1.5 Arial,sans-serif;color:#8d887c}"
home = f'<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Aulabrava: herramientas web gratuitas</title><meta name="description" content="Herramientas web gratuitas y útiles: ayudas y licitaciones para pymes, ahorro y Navidad. Sin registro."><meta property="og:title" content="Aulabrava: herramientas web gratuitas"><meta property="og:description" content="Herramientas web gratuitas y útiles: ayudas y licitaciones para pymes, ahorro y Navidad. Sin registro."><link rel="canonical" href="{SITE}/"><script type="application/ld+json">{{"@context":"https://schema.org","@graph":[{{"@type":"Organization","@id":"https://aulabrava-lab.github.io/#org","name":"Aulabrava","url":"https://aulabrava-lab.github.io/"}},{{"@type":"WebSite","@id":"https://aulabrava-lab.github.io/#web","url":"https://aulabrava-lab.github.io/","name":"Aulabrava","inLanguage":"es","publisher":{{"@id":"https://aulabrava-lab.github.io/#org"}}}}]}}</script><style>{HCSS}</style></head><body><header><div class="w"><h1>Aulabrava</h1><p>Pequeñas herramientas web, gratis y sin registro. Para el negocio, el bolsillo y la mesa de Navidad.</p><p style="margin:14px 0 0"><a href="{SITE}/servicios/">Servicios para pymes: respuestas a reseñas, presupuestos y web de una página</a> · <a href="{SITE}/recursos/">Recursos gratis para tu negocio y tu casa</a></p></div></header><main class="w">{cards}</main><footer><div class="w"><p>Datos de ayudas: Intervención General de la Administración del Estado (BDNS). Datos de licitaciones: TED, Oficina de Publicaciones de la UE. Servicios independientes, sin respaldo oficial.</p><p><a href="{SITE}/privacidad.html">Privacidad y contacto</a> · Actualizado {today.isoformat()}</p></div></footer><script data-goatcounter="https://aulabrava-marcos.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script></body></html>'
_mini = '<section aria-labelledby="mini-webs"><h2 id="mini-webs">Herramientas gratis para casa y trabajo</h2><ul><li><a href="/cuadrante-turnos/">Cuadrante de turnos mensual</a></li><li><a href="/gastos-escolares/">Presupuesto de gastos escolares por hijo</a></li><li><a href="/control-horas/">Control de horas trabajadas y saldo de horas</a></li><li><a href="/gastos-compartidos/">Calculadora de gastos compartidos</a></li><li><a href="/regalos-reyes/">Planificador de regalos de Reyes con tope de gasto</a></li><li><a href="/listas/">Listas para imprimir: mudanza, viaje, hospital y más</a></li></ul><p>Servicio: <a href="/informes-bajo-demanda/">informes de investigación bajo demanda</a> (te respondemos con plazo y condiciones)</p></section>'
if "mini-webs" not in home: home = home.replace("</main>", _mini + "</main>", 1)
write("index.html", home)
pages.append("ayudas/")
write("privacidad.html", head("Privacidad | Aulabrava", "Política de privacidad", "privacidad.html") + '<section><div class="w"><h2>Política de privacidad</h2><p><b>Responsable:</b> Aulabrava (Radar de ayudas, Aulabrava Lab). <b>Contacto y ejercicio de derechos:</b> marcos.iatools@gmail.com. De momento no recogemos correos: los formularios están en pausa. Esta política cubre todos los formularios de esta web.</p>'
 '<p><b>1. Alertas de ayudas y lista de espera del Radar de ayudas.</b> Datos: email, provincia, sector y, en la lista de espera, el plan que te interesa. Finalidad: enviarte las alertas que pides y avisarte cuando abran los planes de pago. Conservación: hasta que te des de baja.</p>'
 '<p><b>2. Listas de espera de herramientas y plantillas (páginas /m/ y similares).</b> Datos: solo tu email y el producto por el que preguntas. Finalidad: avisarte una vez cuando esté listo. Conservación: hasta enviarte ese aviso, o como máximo 12 meses, y antes si te das de baja.</p>'
 '<p><b>3. Informes bajo demanda.</b> Datos: email, formato elegido y el tema que escribes en un campo libre. Pide solo temas genéricos: no escribas datos personales ni confidenciales (tuyos o de terceros). Finalidad: responder a tu petición y, si procede, preparar el informe. Conservación: hasta contestarte y como máximo 6 meses.</p>'
 '<p><b>Base legal:</b> tu consentimiento (casilla del formulario), que puedes retirar cuando quieras. <b>Destinatarios:</b> el proveedor del formulario (Web3Forms), que actúa como encargado del tratamiento y entrega los mensajes al buzón de Aulabrava. No vendemos ni cedemos tus datos a terceros. <b>Estadísticas:</b> usamos GoatCounter, que mide visitas sin cookies y sin identificarte. <b>Derechos:</b> acceso, rectificación, supresión, oposición, limitación y portabilidad escribiendo a marcos.iatools@gmail.com; reclamación ante la AEPD (aepd.es). Cada correo incluirá un enlace o instrucción clara para darte de baja.</p></div></section>' + foot)
for k, v in terr.items():
    p = f"t/{slug(k)}.html"; pages.append(p)
    write(p, head(f"Ayudas y subvenciones para empresas: {k} | Radar de ayudas", f"Últimas convocatorias de ayudas para pymes y autónomos en {k}, de la BDNS.", p) + f'<section><div class="w"><h1>Ayudas para empresas: {html.escape(k)}</h1><p>{len(v)} convocatorias recientes para pymes y autónomos. Datos oficiales de la BDNS, actualizados cada día.</p><ul class="ls">{"".join(li(i) for i in v[:60])}</ul></div></section><section class="faq"><div class="w"><h2>Preguntas frecuentes</h2><h3>¿Qué ayudas hay ahora para empresas en {html.escape(k)}?</h3><p>En esta página están las convocatorias recientes de la BDNS que encajan con pymes y autónomos de {html.escape(k)}, con enlace a la ficha oficial de cada una.</p><h3>¿Cada cuánto se actualiza esta página?</h3><p>Cada día de forma automática, a partir de los datos públicos de la BDNS (Base de Datos Nacional de Subvenciones).</p><h3>¿Dónde están los requisitos y el plazo exactos?</h3><p>En las bases oficiales de cada convocatoria: sigue el enlace oficial de la ficha. Nuestro resumen es orientativo y las bases prevalecen siempre.</p></div></section><script type="application/ld+json">{{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{{"@type":"Question","name":"¿Qué ayudas hay ahora para empresas en {html.escape(k)}?","acceptedAnswer":{{"@type":"Answer","text":"En esta página están las convocatorias recientes de la BDNS que encajan con pymes y autónomos de {html.escape(k)}, con enlace a la ficha oficial de cada una."}}}},{{"@type":"Question","name":"¿Cada cuánto se actualiza esta página?","acceptedAnswer":{{"@type":"Answer","text":"Cada día de forma automática, a partir de los datos públicos de la BDNS (Base de Datos Nacional de Subvenciones)."}}}},{{"@type":"Question","name":"¿Dónde están los requisitos y el plazo exactos?","acceptedAnswer":{{"@type":"Answer","text":"En las bases oficiales de cada convocatoria: sigue el enlace oficial de la ficha. Nuestro resumen es orientativo y las bases prevalecen siempre."}}}}]}}</script><section style="background:#f7faf8"><div class="w"><h2>Avisos por email</h2>{formblock("f"+slug(k)[:8])}</div></section>' + foot)
for k, v in sectp.items():
    p = f"s/{slug(k)}.html"; pages.append(p)
    write(p, head(f"Ayudas y subvenciones para {k.lower()} | Radar de ayudas", f"Convocatorias recientes de ayudas para {k.lower()}.", p) + f'<section><div class="w"><h1>Ayudas para {html.escape(k.lower())}</h1><p>{len(v)} convocatorias recientes. Fuente: BDNS.</p><ul class="ls">{"".join(li(i) for i in v[:60])}</ul></div></section><section style="background:#f7faf8"><div class="w"><h2>Avisos por email</h2>{formblock("g"+slug(k)[:8])}</div></section>' + foot)
def btit(i):
    d = i["d"]
    if len(d) <= 50: return f'BDNS {i["n"]}: {d}'
    c = d[:50]
    c = c if (d[50] == " " or c[-1] in ",;:") else c[:c.rfind(" ")]
    return f'BDNS {i["n"]}: {c.rstrip()}…'
for i in biz[:300]:
    p = f"a/{i['n']}.html"; pages.append(p)
    secs = ", ".join(i["sec"]) or "empresas en general"
    write(p, head(btit(i), f"Convocatoria BDNS {i['n']}: {i['d'][:140]}", p) + f'<section><div class="w"><h1>{html.escape(i["d"])}</h1><p><b>Convocada por:</b> {html.escape(i["l2"])}{(" · "+html.escape(i["l3"])) if i["l3"] and i["l3"]!=i["l2"] else ""}<br><b>Publicada en la BDNS:</b> {i["f"]}<br><b>Sector:</b> {html.escape(secs)}<br><b>Nº de convocatoria:</b> {i["n"]}{xinfo(i)}</p><p><a class="b" href="{OFFICIAL % i["n"]}" rel="nofollow noopener" target="_blank">Ver bases oficiales y plazo</a></p><p class="bd">Resumen automático a partir de los datos públicos de la BDNS. El plazo, los requisitos y la cuantía están en las bases oficiales: léelas antes de solicitar.</p></div></section><section style="background:#f7faf8"><div class="w"><h2>Avisos por email</h2>{formblock("a"+i["n"])}</div></section>' + foot)

withx = [i for i in biz if i.get("x")]
def prow(i):
    x = i["x"]
    return f'<li><b><a href="{SITE}/a/{i["n"]}.html">{html.escape(trunc(i["d"], 170))}</a></b><br><small>{html.escape(i["l2"])} · {eur(x["pres"])} · <b>plazo hasta {dfin(x["fin"])}</b></small></li>'
prov_map = collections.defaultdict(list)
for i in withx:
    for pv in set(i["x"]["prov"]): prov_map[pv].append(i)
top = sorted(withx, key=lambda i: -(i["x"]["pres"] or 0))[:15]
write("ayudas/informe-semanal/index.html", head("Ejemplo de informe semanal de ayudas | Radar de ayudas", "Ejemplo real de informe de ayudas y subvenciones para empresas, generado con datos de la BDNS. El envío semanal por email aún no ha empezado.", "ayudas/informe-semanal/") + f'<section><div class="w"><h1>Informe semanal de ayudas (ejemplo real)</h1><p>Generado el {today.strftime("%d/%m/%Y")} con datos de la BDNS. Analizadas {len(withx)} convocatorias recientes dirigidas a empresas; estas son las 15 con mayor presupuesto. El plan de pago enviaría esto filtrado por tu sector y provincia.</p><ul class="ls">{"".join(prow(i) for i in top)}</ul><p><a class="b" href="{SITE}/ayudas/pymes/">Ver planes</a></p></div></section>' + foot)
pages.append("ayudas/informe-semanal/")
provlinks = ""
for pv, v in sorted(prov_map.items()):
    p = f"provincias/{slug(pv)}.html"; pages.append(p)
    v = sorted(v, key=lambda i: -(i["x"]["pres"] or 0))
    write(p, head(f"Ayudas y subvenciones para empresas en {pv} | Radar de ayudas", f"Convocatorias recientes de ayudas para pymes y autónomos en {pv}, de la BDNS.", p) + f'<section><div class="w"><h1>Ayudas para empresas en {html.escape(pv)}</h1><p>{len(v)} convocatorias recientes con ámbito en {html.escape(pv)}. Fuente: BDNS. Comprueba plazos en las bases oficiales.</p><ul class="ls">{"".join(prow(i) for i in v[:40])}</ul><h2>Avisos por email</h2>{formblock("p"+slug(pv))}</div></section>' + foot)
    provlinks += f'<a href="{SITE}/{p}">{html.escape(pv)} ({len(v)})</a> · '
plans = '<div class="g"><div class="p"><h3>Básico</h3><div class="pr">15 €<small> /mes (precio de lanzamiento)</small></div><ul><li>Aviso semanal de ayudas nuevas de tu sector y provincia (cuando empecemos)</li><li>Plazo, presupuesto y enlace oficial</li></ul></div><div class="p h"><span class="tag">Preventa, sin cobro</span><h3>Profesional</h3><div class="pr">30 €<small> /mes (precio de lanzamiento)</small></div><ul><li>Aviso el mismo día, varios sectores y provincias</li><li>Recordatorio antes de que cierre el plazo</li><li>Resumen en claro de requisitos</li></ul></div></div>'
SELX = '<select name="interes" required><option value="">Me interesa</option><option>Básico (15 €/mes)</option><option>Profesional (30 €/mes)</option><option>Aún no lo sé</option></select>'
write("ayudas/pymes/index.html", head("Aviso de ayudas por sector y provincia | Lista de espera", "Aviso por sector y provincia de las ayudas y subvenciones que encajan con tu negocio. Lista de espera.", "ayudas/pymes/") + f'<section><div class="w"><h1>Que no se te escape ninguna ayuda para tu negocio</h1><p>Cada semana se publican cientos de convocatorias. Te enviaremos solo las de tu sector y tu provincia, con plazo, presupuesto y enlace oficial.</p><p><a class="b" href="{SITE}/ayudas/informe-semanal/">Ver informe de ejemplo real</a></p></div></section><section style="background:#f7faf8"><div class="w"><h2>Planes</h2><p class="bd">Los planes aún no están abiertos y no se cobra nada. No se cobra nada y no hay fecha de apertura.</p>{plans}</div></section><section><div class="w" id="espera"><h2>Avisos por email</h2>{formblock("f3", "Lista de espera: radar de ayudas pymes", SELX)}</div></section><section style="background:#f7faf8"><div class="w"><h2>Por provincia</h2><p>{provlinks}</p><p class="bd">Todavía no tenemos opiniones de clientes porque estamos empezando. Los datos se actualizan solos cada día; el informe de ejemplo es real. El email de aviso aún no se envía automáticamente: de momento recogemos la lista de espera.</p></div></section>' + foot)
pages += ["ayudas/pymes/"]
# Borra paginas antiguas ya no vigentes (convenios, nominativas, plazos vencidos)
_keep = set(pages)
for _d in ("a", "t", "s", "provincias"):
    if os.path.isdir(_d):
        for _f in os.listdir(_d):
            if _f.endswith(".html") and f"{_d}/{_f}" not in _keep:
                os.remove(os.path.join(_d, _f))
urls = "".join(f"<url><loc>{SITE}/{p if p!='index.html' else ''}</loc><lastmod>{today.isoformat()}</lastmod></url>" for p in pages)
urls += "".join(f"<url><loc>{SITE}/{p}/</loc><lastmod>{today.isoformat()}</lastmod></url>" for p in ["opositores","ayudas/pymes","ayudas/informe-semanal","navidad","reyes","amigo-invisible","nochevieja","mi-ano","adviento","papa-noel","cuenta-atras","bingo-navidad","felicitacion-empresa","presupuesto-navidad","reto-ahorro-52-semanas","compra-navidad","menu-navidad","suscripciones","licitaciones","contador","finiquito","cuota-autonomos","cuota-autonomos-2027","propositos-2027","plazos-autonomo-2027","checklist-ia","cuadrante-turnos","gastos-escolares","control-horas","gastos-compartidos","regalos-reyes","recetario","prueba-tu-idea","informes-bajo-demanda","servicios","recursos","contestalo"])
urls += "".join(f"<url><loc>{SITE}/{p}</loc><lastmod>{today.isoformat()}</lastmod></url>" for p in ["listas/bolsa-hospital-parto.html","listas/mudanza.html","listas/vacaciones-con-ninos.html","listas/viaje-en-coche.html","listas/viaje-en-familia.html"])
if os.path.exists("sitemap_extra.txt"):
    _have = set(re.findall(r"<loc>(.*?)</loc>", urls))
    for _l in open("sitemap_extra.txt", encoding="utf-8").read().split():
        _f = _l.replace(SITE + "/", "")
        _f = _f + "index.html" if _f.endswith("/") else _f
        if _l not in _have and os.path.exists(_f):
            urls += f"<url><loc>{_l}</loc><lastmod>{today.isoformat()}</lastmod></url>"
_seen = set(); _u = []
for _m in re.finditer(r"<url>.*?</url>", urls):
    _k = re.search(r"<loc>(.*?)</loc>", _m.group(0)).group(1)
    if _k not in _seen: _seen.add(_k); _u.append(_m.group(0))
urls = "".join(_u)
write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\nSitemap: {SITE}/licitaciones/sitemap.xml\n")
print("ok", len(pages), "pages", nrows, nbiz)
