import json, urllib.request, html, datetime, os, collections, re, unicodedata
KEY = "ec8566a2-997e-42ec-95de-10b1a513db5e"
SITE = "https://aulabrava-lab.github.io"
BASE = SITE + "/licitaciones"
today = datetime.date.today()
def post(page):
    body = json.dumps({"query": "organisation-country-buyer=ESP AND notice-type=cn-standard AND deadline-receipt-tender-date-lot>=%s" % today.strftime("%Y%m%d"),
        "fields": ["notice-title", "publication-date", "buyer-name", "deadline-receipt-tender-date-lot", "publication-number", "main-classification-proc", "place-of-performance-subdiv-lot", "estimated-value-lot", "estimated-value-cur-lot"],
        "limit": 250, "page": page}).encode()
    req = urllib.request.Request("https://api.ted.europa.eu/v3/notices/search", body, {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=60))
notices = []; total = 0
for p in range(1, 11):
    try:
        d = post(p)
    except Exception as e:
        print("api error", e); break
    total = d.get("totalNoticeCount", 0)
    notices += d.get("notices", [])
    if len(notices) >= total: break
if not notices: raise SystemExit("no data")
CPV = {"45": "Obras y construcción", "72": "Informática y software", "79": "Servicios a empresas, consultoría y formación", "71": "Ingeniería y arquitectura", "50": "Mantenimiento y reparación", "90": "Limpieza, residuos y medio ambiente", "34": "Vehículos y transporte", "33": "Material sanitario", "30": "Equipos de oficina e informática", "15": "Alimentación", "55": "Hostelería y restauración", "80": "Educación y formación", "85": "Servicios sanitarios y sociales", "60": "Transporte", "39": "Mobiliario", "64": "Correos y telecomunicaciones", "92": "Cultura y ocio", "09": "Energía y combustibles", "31": "Material eléctrico", "32": "Telecomunicaciones y audiovisual", "35": "Seguridad y defensa", "38": "Equipos de laboratorio", "42": "Maquinaria industrial", "44": "Materiales de construcción", "48": "Paquetes de software", "65": "Agua, gas y electricidad", "66": "Servicios financieros y seguros", "73": "Investigación y desarrollo", "75": "Administración pública", "77": "Agricultura y jardinería", "98": "Otros servicios", "03": "Agricultura y pesca", "18": "Ropa y calzado", "22": "Impresos y papel", "37": "Deporte e instrumentos"}
NUTS = {"ES111": "A Coruña", "ES112": "Lugo", "ES113": "Ourense", "ES114": "Pontevedra", "ES120": "Asturias", "ES130": "Cantabria", "ES211": "Araba/Álava", "ES212": "Gipuzkoa", "ES213": "Bizkaia", "ES220": "Navarra", "ES230": "La Rioja", "ES241": "Huesca", "ES242": "Teruel", "ES243": "Zaragoza", "ES300": "Madrid", "ES411": "Ávila", "ES412": "Burgos", "ES413": "León", "ES414": "Palencia", "ES415": "Salamanca", "ES416": "Segovia", "ES417": "Soria", "ES418": "Valladolid", "ES419": "Zamora", "ES421": "Albacete", "ES422": "Ciudad Real", "ES423": "Cuenca", "ES424": "Guadalajara", "ES425": "Toledo", "ES431": "Badajoz", "ES432": "Cáceres", "ES511": "Barcelona", "ES512": "Girona", "ES513": "Lleida", "ES514": "Tarragona", "ES521": "Alicante / Alacant", "ES522": "Castellón / Castelló", "ES523": "Valencia / València", "ES531": "Eivissa y Formentera", "ES532": "Mallorca", "ES533": "Menorca", "ES611": "Almería", "ES612": "Cádiz", "ES613": "Córdoba", "ES614": "Granada", "ES615": "Huelva", "ES616": "Jaén", "ES617": "Málaga", "ES618": "Sevilla", "ES620": "Murcia", "ES630": "Ceuta", "ES640": "Melilla", "ES703": "El Hierro", "ES704": "Fuerteventura", "ES705": "Gran Canaria", "ES706": "La Gomera", "ES707": "La Palma", "ES708": "Lanzarote", "ES709": "Tenerife"}
def pick(d, k="spa"):
    if isinstance(d, dict): return d.get(k) or next(iter(d.values()), "")
    return d or ""
items = []
for n in notices:
    t = pick(n.get("notice-title")); t = t.split(" – ", 2)[-1] if " – " in t else t
    buyer = pick(n.get("buyer-name")); buyer = buyer[0] if isinstance(buyer, list) and buyer else buyer
    dl = sorted(set(x[:10] for x in n.get("deadline-receipt-tender-date-lot", []) if x))
    cpv = (n.get("main-classification-proc") or [""])[0][:2]
    codes = [c for c in (n.get("place-of-performance-subdiv-lot") or []) if c in NUTS]
    prov = collections.Counter(codes).most_common(1)[0][0] if codes else ""
    cur = (n.get("estimated-value-cur-lot") or [""])[0]
    try: val = round(sum(float(x) for x in (n.get("estimated-value-lot") or []))) if cur == "EUR" else 0
    except Exception: val = 0
    items.append(dict(prov=NUTS.get(prov, ""), val=val, id=n["publication-number"], t=re.sub(r"\s+", " ", t).strip(), b=str(buyer), dl=dl[0] if dl else "", pub=n.get("publication-date", "")[:10], cat=CPV.get(cpv, "Otros")))
items.sort(key=lambda i: i["dl"] or "9999")
def slug(s):
    s = unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:60] or "x"
CSS = """*{box-sizing:border-box}body{font-family:Inter,Segoe UI,Arial,sans-serif;margin:0;color:#14213d;line-height:1.55}a{color:#1d4ed8}.w{max-width:980px;margin:0 auto;padding:0 20px}nav{border-bottom:1px solid #e3e8f5;position:sticky;top:0;background:#fff}nav .w{display:flex;justify-content:space-between;align-items:center;padding:14px 20px}nav b{color:#1d4ed8}.hero{background:linear-gradient(135deg,#1d4ed8,#172a72);color:#fff;padding:52px 0}.hero h1{font-size:2.1rem;line-height:1.2;margin:0 0 12px}.hero p{max-width:640px;font-size:1.1rem}.b{display:inline-block;background:#ffc83d;color:#14213d!important;padding:12px 22px;border-radius:10px;font-weight:700;text-decoration:none;border:0;cursor:pointer;font-size:1rem}.b.o{background:#fff;border:2px solid #1d4ed8;color:#1d4ed8!important}section{padding:36px 0}h2{font-size:1.5rem;margin:0 0 14px}.g{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:16px}.c{background:#f3f6fd;border-radius:14px;padding:20px}.p{border:2px solid #dbe3f7;border-radius:16px;padding:22px}.p.h{border-color:#1d4ed8;box-shadow:0 6px 24px rgba(29,78,216,.15)}.pr{font-size:2rem;font-weight:800}.pr small{font-size:.85rem;font-weight:400;color:#556}.tag{background:#ffc83d;font-size:.75rem;font-weight:700;border-radius:20px;padding:2px 10px}form{display:grid;gap:10px;max-width:520px}input,select{padding:12px;border:1px solid #c5d0ee;border-radius:10px;font-size:1rem;width:100%}label.k{font-size:.85rem;color:#556}.ls{list-style:none;padding:0;margin:0}.ls li{padding:12px 0;border-bottom:1px solid #e3e8f5}.ls small{color:#667}.st{display:flex;gap:20px;flex-wrap:wrap}.st div{background:#fff;color:#14213d;border-radius:12px;padding:12px 18px}.st b{font-size:1.5rem;display:block}footer{background:#101a45;color:#cdd6f6;padding:28px 0;font-size:.85rem}footer a{color:#fff}.bd{background:#fff8e1;border:1px solid #ffe08a;border-radius:10px;padding:12px;font-size:.9rem}"""
def head(title, desc, canon):
    return f'<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}"><link rel="canonical" href="{BASE}/{canon}"><style>{CSS}</style></head><body><nav><div class="w"><b>Radar de licitaciones</b><a class="b" href="{BASE}/#alerta">Alerta gratis</a></div></nav>'
def form(fid, plan="Alerta semanal gratis", extra=""):
    cats = "".join(f"<option>{c}</option>" for c in CPV.values())
    return f'<form action="https://api.web3forms.com/submit" method="POST" id="{fid}"><input type="hidden" name="access_key" value="{KEY}"><input type="hidden" name="subject" value="Radar de licitaciones: {plan}"><input type="hidden" name="plan" value="{plan}"><input type="checkbox" name="botcheck" style="display:none">{extra}<input type="email" name="email" placeholder="Tu email de empresa" required><input name="provincia" placeholder="Provincia donde trabajas" required><select name="sector" required><option value="">Qué tipo de contratos te interesan</option>{cats}<option>Otros</option></select><label class="k"><input type="checkbox" required style="width:auto"> Acepto recibir este servicio por email y la <a href="{SITE}/privacidad.html">política de privacidad</a>. Puedes darte de baja cuando quieras.</label><button class="b" type="submit">{"Apuntarme" if "gratis" in plan else "Entrar en la lista de espera"}</button></form>'
def li(i):
    return f'<li><b><a href="{BASE}/l/{i["id"]}.html">{html.escape(i["t"][:170])}</a></b><br><small>{html.escape(i["b"])} · {html.escape(i["cat"])} · plazo hasta {i["dl"] or "ver anuncio"}</small></li>'
foot = f'<footer><div class="w"><p>Radar de licitaciones es un servicio informativo independiente. Datos de TED (Diario Oficial de la UE), contratos por encima del umbral europeo. No tramitamos ofertas: comprueba siempre el anuncio oficial y sus plazos.</p><p><a href="{SITE}/privacidad.html">Privacidad</a> · <a href="{SITE}/">Radar de ayudas</a> · <a href="{SITE}/suscripciones/">Detector de suscripciones</a> · <a href="{SITE}/navidad/">Navidad</a> · Actualizado {today.isoformat()}</p></div></footer><script data-goatcounter="https://aulabrava.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script></body></html>'
def write(p, c):
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True); open(p, "w", encoding="utf-8").write(c)
cats = collections.defaultdict(list)
for i in items: cats[i["cat"]].append(i)
catlinks = "".join(f'<li><a href="{BASE}/c/{slug(k)}.html">{html.escape(k)}</a> <small>({len(v)})</small></li>' for k, v in sorted(cats.items(), key=lambda kv: -len(kv[1])))
idx = head("Radar de licitaciones públicas en España | Alertas para pymes", "Te avisamos de las licitaciones públicas abiertas que encajan con tu empresa. Alerta semanal gratis.", "") + f'''<div class="hero"><div class="w"><h1>Las licitaciones públicas que encajan con tu empresa, sin buscar</h1><p>Cada semana se abren cientos de contratos públicos. Te avisamos de los de tu zona y tu actividad, con el plazo y el enlace oficial.</p><p><a class="b" href="#alerta">Quiero la alerta semanal gratis</a> &nbsp; <a class="b o" href="#planes">Ver planes</a></p><div class="st"><div><b>{len(items)}</b>licitaciones abiertas hoy</div><div><b>{len(cats)}</b>categorías</div><div><b>{today.strftime("%d/%m/%Y")}</b>actualizado</div></div></div></div>
<section><div class="w" id="alerta"><h2>Alerta semanal gratis</h2><p>Un email por semana con los contratos nuevos de tu actividad. Sin coste.</p>{form("f1")}</div></section>
<section id="planes" style="background:#f7f9fe"><div class="w"><h2>Planes</h2><p class="bd">Estamos empezando y los planes de pago aún no están abiertos. Apuntarte a la lista no cuesta ni compromete nada. Quien se apunte antes tendrá precio de lanzamiento.</p><br><div class="g"><div class="p"><h3>Gratis</h3><div class="pr">0 €</div><ul><li>Informe semanal de muestra en la web</li><li>Canal RSS por sector</li><li>Enlace oficial a cada anuncio</li></ul><a class="b o" href="{BASE}/informe-semanal/">Ver el informe</a></div><div class="p h"><span class="tag">Lista de espera</span><h3>Básico</h3><div class="pr">15 €<small> /mes</small></div><ul><li>Informe semanal por email de 1 sector y 1 provincia</li><li>Fecha límite y valor estimado de cada contrato</li></ul><a class="b" href="{BASE}/pymes/#espera">Apuntarme</a></div><div class="p"><span class="tag">Lista de espera</span><h3>Profesional</h3><div class="pr">30 €<small> /mes</small></div><ul><li>Hasta 3 sectores y varias provincias</li><li>Aviso diario y recordatorio antes del plazo</li><li>Exportación a Excel</li></ul><a class="b o" href="{BASE}/pymes/#espera">Apuntarme</a></div></div><p><a href="{BASE}/pymes/">Ver cómo funciona para pymes</a></p></div></section>
<section><div class="w" id="espera"><h2>Lista de espera de los planes de pago</h2><p>Déjanos tu email y te escribimos cuando abra. No se cobra nada ahora.</p>{form("f2", "Lista de espera: alerta diaria o informe", '<select name="interes" required><option value="">Me interesa</option><option>Básico (15 €/mes)</option><option>Profesional (30 €/mes)</option></select>')}</div></section>
<section style="background:#f7f9fe"><div class="w"><div class="g"><div><h2>Próximos plazos</h2><ul class="ls">{"".join(li(i) for i in items[:12])}</ul></div><div><h2>Por categoría</h2><ul class="ls">{catlinks}</ul></div></div></div></section>
<section><div class="w"><h2>Qué puedes comprobar tú mismo</h2><p>Aún no tenemos opiniones de clientes porque acabamos de empezar. Cada licitación enlaza a su anuncio oficial en TED y los datos se actualizan cada día automáticamente.</p></div></section>''' + foot
write("licitaciones/index.html", idx)
pages = ["licitaciones/"]
for k, v in cats.items():
    p = f"licitaciones/c/{slug(k)}.html"; pages.append(p[:])
    write(p, head(f"Licitaciones abiertas: {k} | Radar de licitaciones", f"Licitaciones públicas abiertas de {k.lower()} en España.", f"c/{slug(k)}.html") + f'<section><div class="w"><h1>Licitaciones abiertas: {html.escape(k)}</h1><p>{len(v)} contratos con plazo abierto. Fuente: TED.</p><ul class="ls">{"".join(li(i) for i in v[:80])}</ul></div></section><section style="background:#f7f9fe"><div class="w"><h2>Recibe las nuevas por email</h2>{form("c"+slug(k)[:8])}</div></section>' + foot)
for i in (items[:400] + [x for x in items[400:] if x["pub"] >= (today - datetime.timedelta(days=7)).isoformat()]):
    p = f"licitaciones/l/{i['id']}.html"; pages.append(p)
    write(p, head(i["t"][:90] + " | Radar de licitaciones", f"Licitación {i['id']} en TED: {i['t'][:140]}", f"l/{i['id']}.html") + f'<section><div class="w"><h1>{html.escape(i["t"])}</h1><p><b>Organismo:</b> {html.escape(i["b"])}<br><b>Categoría:</b> {html.escape(i["cat"])}<br><b>Publicada:</b> {i["pub"]}<br><b>Plazo de presentación:</b> {i["dl"] or "ver anuncio"}<br><b>Nº de anuncio TED:</b> {i["id"]}</p><p><a class="b" href="https://ted.europa.eu/es/notice/{i["id"]}/html" rel="nofollow noopener" target="_blank">Ver anuncio oficial</a></p><p class="bd">Resumen automático a partir de datos públicos de TED. Requisitos, importe y plazos exactos: en el anuncio oficial.</p></div></section><section style="background:#f7f9fe"><div class="w"><h2>¿Te avisamos de contratos parecidos?</h2>{form("l"+i["id"].replace("-", ""))}</div></section>' + foot)

# ---- Radar pymes: informe semanal, feeds RSS, provincias, pagina de producto ----
def eur(v): return f"{v:,.0f} €".replace(",", ".") if v else "valor no indicado"
def li2(i):
    return f'<li><b><a href="{BASE}/l/{i["id"]}.html">{html.escape(i["t"][:150])}</a></b><br><small>{html.escape(i["b"])} · {html.escape(i["prov"] or "ámbito no indicado")} · {eur(i["val"])} · plazo {i["dl"] or "ver anuncio"}</small></li>'
week = (today - datetime.timedelta(days=7)).isoformat()
newi = [i for i in items if i["pub"] >= week]
bycat = collections.defaultdict(list)
for i in newi: bycat[i["cat"]].append(i)
rep = "".join(f'<h2>{html.escape(k)} <small>({len(v)} nuevas)</small></h2><ul class="ls">{"".join(li2(i) for i in v[:6])}</ul>' for k, v in sorted(bycat.items(), key=lambda kv: -len(kv[1])))
pages.append("licitaciones/informe-semanal/")
write("licitaciones/informe-semanal/index.html", head("Informe semanal de licitaciones públicas (muestra) | Radar de licitaciones", "Muestra real del informe semanal: licitaciones publicadas en la última semana por sector, con provincia, valor estimado y plazo.", "informe-semanal/") + f'<div class="hero"><div class="w"><h1>Informe semanal de licitaciones</h1><p>Muestra real, generada hoy ({today.isoformat()}) con datos de TED: {len(newi)} licitaciones nuevas en los últimos 7 días en España. Así sería el informe que recibirías por email.</p></div></div><section><div class="w"><p class="bd">Solo incluye contratos por encima del umbral europeo publicados en TED. No es la lista completa de contratación pública. Comprueba siempre el anuncio oficial.</p><br>{rep or "<p>Esta semana no hay licitaciones nuevas en los datos.</p>"}<p><a class="b" href="{BASE}/pymes/#espera">Quiero este informe de mi sector y provincia</a></p></div></section>' + foot)
os.makedirs("licitaciones/feeds", exist_ok=True)
def esc(x): return html.escape(x, quote=True)
feedlinks = ""
for k, v in cats.items():
    fp = f"licitaciones/feeds/{slug(k)}.xml"; pages.append(fp)
    latest = sorted(v, key=lambda i: i["pub"], reverse=True)[:40]
    ents = "".join(f'<entry><title>{esc(i["t"][:160])}</title><link href="{BASE}/l/{i["id"]}.html"/><id>urn:ted:{i["id"]}</id><updated>{(i["pub"] or today.isoformat())}T00:00:00Z</updated><summary>{esc(i["b"])} · {esc(i["prov"] or "ámbito no indicado")} · plazo {i["dl"] or "ver anuncio"}</summary></entry>' for i in latest)
    write(fp, f'<?xml version="1.0" encoding="utf-8"?><feed xmlns="http://www.w3.org/2005/Atom"><title>Licitaciones: {esc(k)}</title><id>{BASE}/feeds/{slug(k)}.xml</id><updated>{today.isoformat()}T00:00:00Z</updated><link rel="self" href="{BASE}/feeds/{slug(k)}.xml"/>{ents}</feed>')
    feedlinks += f'<li><a href="{BASE}/feeds/{slug(k)}.xml">{esc(k)}</a> <small>({len(v)} abiertas)</small></li>'
byprov = collections.defaultdict(list)
for i in items:
    if i["prov"]: byprov[i["prov"]].append(i)
provlinks = ""
for k, v in sorted(byprov.items(), key=lambda kv: -len(kv[1])):
    pp = f"licitaciones/provincias/{slug(k)}.html"; pages.append(pp)
    write(pp, head(f"Licitaciones abiertas en {k} | Radar de licitaciones", f"Licitaciones públicas abiertas en {k}: sector, valor estimado y plazo.", f"provincias/{slug(k)}.html") + f'<section><div class="w"><h1>Licitaciones abiertas en {html.escape(k)}</h1><p>{len(v)} contratos abiertos. Ordenados por plazo.</p><ul class="ls">{"".join(li2(i) for i in v[:150])}</ul></div></section>' + foot)
    provlinks += f'<li><a href="{BASE}/provincias/{slug(k)}.html">{html.escape(k)}</a> <small>({len(v)})</small></li>'
provopts = "".join(f"<option>{p}</option>" for p in sorted(set(NUTS.values())))
secopts = "".join(f"<option>{c}</option>" for c in CPV.values())
pf = f'<form action="https://api.web3forms.com/submit" method="POST" id="fp"><input type="hidden" name="access_key" value="{KEY}"><input type="hidden" name="subject" value="Radar pymes: lista de espera"><input type="checkbox" name="botcheck" style="display:none"><select name="plan" required><option value="">Plan</option><option>Básico (15 €/mes)</option><option>Profesional (30 €/mes)</option></select><select name="sector" required><option value="">Sector principal</option>{secopts}<option>Otros</option></select><select name="provincia" required><option value="">Provincia</option>{provopts}</select><input type="email" name="email" placeholder="Email de empresa" required><label class="k"><input type="checkbox" required style="width:auto"> Acepto que me escriban sobre este servicio y la <a href="{SITE}/privacidad.html">política de privacidad</a>. Sin compromiso ni cobro. Baja cuando quieras.</label><button class="b" type="submit">Apuntarme a la lista de espera</button></form>'
pages.append("licitaciones/pymes/")
write("licitaciones/pymes/index.html", head("Licitaciones para pymes: aviso semanal por sector y provincia | Radar de licitaciones", "Recibe cada semana las licitaciones públicas de tu sector y tu provincia, con plazo y valor estimado. Lista de espera, sin compromiso.", "pymes/") + f'''<div class="hero"><div class="w"><h1>Las licitaciones de tu sector y tu provincia, cada semana</h1><p>Si vendes servicios, obras o suministros, parte de tu mercado se contrata por licitación pública. Te lo resumimos: qué se abre, quién lo convoca, cuánto vale y hasta cuándo.</p><p><a class="b" href="#espera">Lista de espera</a> <a class="b o" href="{BASE}/informe-semanal/">Ver informe de muestra</a></p></div></div>
<section><div class="w"><h2>Qué funciona hoy y qué no</h2><div class="g"><div class="c"><h3>Ya funciona</h3><ul><li>Datos reales de TED actualizados cada día</li><li><a href="{BASE}/informe-semanal/">Informe semanal de muestra</a></li><li>Canal RSS por sector (abajo)</li><li>Páginas por provincia</li></ul></div><div class="c"><h3>Abre con la lista de espera</h3><ul><li>Envío por email del informe a tu medida</li><li>Aviso diario y recordatorio de plazos</li><li>Exportación a Excel</li></ul></div></div><p class="bd">Aún no tenemos clientes ni opiniones. Cubrimos contratos por encima del umbral europeo (TED), no toda la contratación pública. No presentamos ofertas por ti.</p></div></section>
<section style="background:#f7f9fe"><div class="w"><h2>Planes (aún no abiertos)</h2><div class="g"><div class="p h"><h3>Básico</h3><div class="pr">15 €<small> /mes</small></div><ul><li>Informe semanal por email</li><li>1 sector y 1 provincia</li><li>Plazo y valor estimado de cada contrato</li></ul></div><div class="p"><h3>Profesional</h3><div class="pr">30 €<small> /mes</small></div><ul><li>Hasta 3 sectores y varias provincias</li><li>Aviso diario y recordatorio antes del plazo</li><li>Exportación a Excel</li></ul></div></div><p><small>Precios orientativos de lanzamiento. No se cobra nada ahora.</small></p></div></section>
<section><div class="w" id="espera"><h2>Lista de espera</h2>{pf}</div></section>
<section style="background:#f7f9fe"><div class="w"><div class="g"><div><h2>Canal RSS por sector</h2><ul class="ls">{feedlinks}</ul></div><div><h2>Por provincia</h2><ul class="ls">{provlinks}</ul></div></div></div></section>''' + foot)

urls = "".join(f"<url><loc>{SITE}/{p}</loc></url>" for p in pages if p.endswith("/") or p.endswith(".html"))
write("licitaciones/sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
print("ok", len(items), "licitaciones", len(pages), "pages")

# --- CTAs hacia la tienda Gumroad (idempotente, con UTM) ---
def _cta_inject():
    G = "https://aulabrava.gumroad.com/l/%s?utm_source=web&utm_medium=cta&utm_campaign=%s"
    AG = ("Agenda imprimible con planificador semanal, hábitos y gastos, por 5 €.", "agenda-habitos-gastos", 5)
    D = {
        "ayudas": ("¿Quieres las ayudas abiertas ya ordenadas por plazo y con enlace oficial? Informe en PDF por 5 €. Con el código AULA30, un 30 % menos hasta el 13 de diciembre.", "onfsnp", "ayudas"),
        "licitaciones": ("¿Quieres saber quién gana los contratos de tu sector y por qué importe? Excel con 1.000 adjudicaciones recientes, filtrable, por 15 €. Código AULA30: -30 % hasta el 13 de diciembre.", "yaqacf", "licitaciones"),
        "suscripciones": ("¿Quieres llevar el control cada mes en papel? Pack imprimible con presupuesto mensual, suscripciones, deudas y ahorro, por 5 €.", "nizypr", "suscripciones"),
        "presupuesto-navidad": ("Lleva el presupuesto de tu casa todo el año con una hoja de Excel con fórmulas, por 9 €.", "onmqwn", "presupuesto-navidad"),
        "reto-ahorro-52-semanas": ("El pack imprimible de presupuesto familiar incluye hojas de ahorro, suscripciones y deudas, por 5 €.", "nizypr", "reto-ahorro"),
        "opositores": ("Planifica tu oposición en 12 semanas con un pack imprimible, por 7 €. Código AULA30: -30 % hasta el 13 de diciembre.", "mtrmn", "opositores"),
    }
    for p in ["navidad", "reyes", "amigo-invisible", "nochevieja", "adviento", "papa-noel", "cuenta-atras", "bingo-navidad"]:
        D[p] = ("¿Organizamos tu 2027? " + AG[0], "agenda-habitos-gastos", "navidad2026")
    D["mi-ano"] = ("¿Propósitos de año nuevo? " + AG[0], "agenda-habitos-gastos", "mi-ano")
    D["ayudas/pymes"] = D["ayudas"]; D["ayudas/informe-semanal"] = D["ayudas"]
    n = 0
    for path, (txt, pid, camp) in D.items():
        f = path + "/index.html"
        if not os.path.exists(f): continue
        s = open(f, encoding="utf-8").read()
        if "<!--cta-->" in s or ("/l/" + pid) in s: continue
        box = ('<!--cta--><div style="max-width:760px;margin:36px auto;padding:18px 22px;border:1px solid #d8c9a0;'
               'background:#fffaf0;color:#222;border-radius:8px;font:16px/1.5 Arial,sans-serif">%s '
               '<a style="color:#8a5a00;font-weight:bold" href="%s">Ver en la tienda</a></div>') % (txt, G % (pid, camp))
        k = s.rfind("<script data-goatcounter")
        if k < 0: k = s.rfind("</body>")
        if k < 0: continue
        open(f, "w", encoding="utf-8").write(s[:k] + box + s[k:]); n += 1
    print("cta injected", n)
try: _cta_inject()
except Exception as e: print("cta error", e)

# --- MVP: pagina del Kit del autonomo (mide clics en comprar) ---
def _kit_page():
    U = "https://aulabrava.gumroad.com/l/%s?utm_source=web&utm_medium=mvp&utm_campaign=kit"
    css = ("*{box-sizing:border-box}body{margin:0;background:#0f1115;color:#ece8df;font:18px/1.6 Georgia,serif}.w{max-width:760px;margin:0 auto;padding:0 22px}"
           "a{color:#e8c872}h1{font-weight:400;font-size:clamp(34px,7vw,58px);line-height:1.1;margin:56px 0 12px}h2{font-weight:400;color:#e8c872;margin:40px 0 10px}"
           ".b{display:inline-block;background:#e8c872;color:#111;text-decoration:none;padding:14px 26px;border-radius:4px;font:bold 18px Arial,sans-serif}"
           "li{margin:8px 0}small,.n{color:#a8a396;font:14px/1.5 Arial,sans-serif}.p{font-size:34px;color:#e8c872}s{color:#8d887c}")
    body = ('<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>Kit del autónomo: contratos, IVA e IRPF trimestral y ayudas | Aulabrava</title>'
            '<meta name="description" content="Tres packs para autónomos en España: contratos y papeles, control trimestral de IVA e IRPF en Excel e informe de ayudas. 24 € en lugar de 31 €.">'
            '<link rel="canonical" href="https://aulabrava-lab.github.io/kit/"><style>' + css + '</style></head><body><div class="w">'
            '<h1>Kit del autónomo</h1><p>Los papeles, el control trimestral y las ayudas abiertas, en un solo pack.</p>'
            '<p class="p"><s>31 €</s> 24 €</p>'
            '<p><a class="b" data-goatcounter-click="kit-comprar" data-goatcounter-title="Kit: clic en comprar" href="' + (U % "jouql") + '">Comprar el Kit (24 €)</a></p>'
            '<p class="n">Código AULA30: 30 % de descuento hasta el 13 de diciembre. Pago y descarga en Gumroad.</p>'
            '<h2>Qué incluye</h2><ul>'
            '<li><b>Pack de contratos y papeles del autónomo (PDF, 9 páginas A4):</b> presupuesto, encargo de servicios, factura, recibo, NDA, reclamación de pago y acta de cierre. <a href="' + (U % "gdkfy") + '">Ver ficha</a></li>'
            '<li><b>Control trimestral para autónomos (Excel, 7 hojas):</b> ingresos, gastos, IVA (modelo 303), IRPF (modelo 130) y resumen del año, con fórmulas. Funciona en Excel, LibreOffice y Google Sheets. <a href="' + (U % "vvawa") + '">Ver ficha</a></li>'
            '<li><b>Informe de ayudas para pymes y autónomos (PDF):</b> convocatorias abiertas con plazo y enlace oficial. <a href="' + (U % "onfsnp") + '">Ver ficha</a></li></ul>'
            '<p><a class="b" data-goatcounter-click="kit-comprar-2" data-goatcounter-title="Kit: clic en comprar (abajo)" href="' + (U % "jouql") + '">Comprar el Kit (24 €)</a></p>'
            '<p class="n">Material informativo y modelos orientativos. No es asesoramiento legal ni fiscal: confirma siempre con tu gestor. <a href="https://aulabrava-lab.github.io/privacidad.html">Privacidad y contacto</a></p>'
            '</div><script data-goatcounter="https://aulabrava.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script></body></html>')
    os.makedirs("kit", exist_ok=True)
    open("kit/index.html", "w", encoding="utf-8").write(body)
    try:
        s = open("sitemap.xml", encoding="utf-8").read()
        if "/kit/" not in s:
            open("sitemap.xml", "w", encoding="utf-8").write(s.replace("</urlset>", "<url><loc>https://aulabrava-lab.github.io/kit/</loc></url></urlset>"))
    except Exception as e: print("sitemap", e)
    print("kit page ok")
try: _kit_page()
except Exception as e: print("kit error", e)

# --- Plantilla de MVPs: una lista de datos genera cada pagina (lista de espera medida) ---
MVPS = [
 ("alerta-ayudas-autonomos","Alerta de ayudas para autónomos","Un email por semana con las subvenciones nuevas para autónomos de tu provincia.",["Fuente oficial: Base de Datos Nacional de Subvenciones","Plazo y enlace oficial en cada aviso","Gratis durante el lanzamiento"],"Alerta semanal gratis"),
 ("planificador-tfg","Planificador de TFG y TFM","Calendario por semanas, lista de tareas y control de fuentes para llegar a la entrega sin agobios.",["Plan inverso desde la fecha de entrega","Registro de bibliografía y tutorías","PDF imprimible y Excel"],"Lista de espera"),
 ("gestor-alquiler-propietarios","Gestor de alquiler para propietarios","Recibos, subidas de renta, fianzas y gastos de cada inquilino en un Excel.",["Control de cobros mes a mes","Aviso de revisión de renta","Resumen anual para la declaración"],"Lista de espera"),
 ("presupuesto-boda","Presupuesto de boda","Lo presupuestado frente a lo pagado, por proveedor, con plazos de pago.",["Categorías típicas ya preparadas","Reparto de gastos entre dos personas","Excel y Google Sheets"],"Lista de espera"),
 ("agenda-freelance-2027","Agenda del freelance 2027","Proyectos, horas, facturas y objetivos del año en un solo documento.",["Vista semanal y mensual","Horas por cliente","PDF imprimible"],"Lista de espera"),
 ("plantillas-docentes","Plantillas para docentes","Programaciones, rúbricas y registros de evaluación editables.",["Rúbricas listas para adaptar","Registro de evaluación con media","Word y Excel"],"Lista de espera"),
 ("pequetareas","PequeTareas","Tablero de tareas y recompensas para niños, imprimible.",["Rutinas de mañana y tarde","Tablas de recompensas","PDF A4"],"Lista de espera"),
 ("guia-scorm-moodle","Guía de SCORM en Moodle","Cómo preparar, subir y comprobar un paquete SCORM sin errores.",["Paso a paso con lista de comprobación","Errores frecuentes y su solución","PDF corto"],"Lista de espera"),
]
def _mvp_pages():
    S = "https://aulabrava-lab.github.io"
    css = ("*{box-sizing:border-box}body{margin:0;background:#0f1115;color:#ece8df;font:18px/1.6 Georgia,serif}.w{max-width:720px;margin:0 auto;padding:0 22px}a{color:#e8c872}"
           "h1{font-weight:400;font-size:clamp(32px,7vw,52px);line-height:1.1;margin:52px 0 12px}li{margin:8px 0}input,button{font:17px Arial,sans-serif;padding:13px;margin:6px 0;width:100%;border-radius:4px;border:1px solid #555;background:#1a1d24;color:#ece8df}"
           "button{background:#e8c872;color:#111;font-weight:bold;border:0;cursor:pointer}.k{display:block;font:13px/1.4 Arial,sans-serif;color:#a8a396}.k input{width:auto;display:inline}small{color:#a8a396;font:14px Arial,sans-serif}")
    def page(title, desc, canon, inner):
        return ('<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s | Aulabrava</title><meta name="description" content="%s"><link rel="canonical" href="%s/%s"><style>%s</style></head><body><div class="w">%s'
                '<p><small>Aulabrava · <a href="%s/privacidad.html">Privacidad</a></small></p></div><script data-goatcounter="https://aulabrava.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script></body></html>') % (html.escape(title), html.escape(desc), S, canon, css, inner, S)
    links = ""
    for slug_, t, d, bl, cta in MVPS:
        lis = "".join("<li>%s</li>" % html.escape(b) for b in bl)
        form = ('<form action="https://api.web3forms.com/submit" method="POST"><input type="hidden" name="access_key" value="%s"><input type="hidden" name="subject" value="MVP %s: %s"><input type="hidden" name="redirect" value="%s/m/gracias.html">'
                '<input type="checkbox" name="botcheck" style="display:none"><input type="email" name="email" placeholder="Tu email" required>'
                '<label class="k"><input type="checkbox" required> Acepto que Aulabrava use mi email solo para avisarme una vez cuando esté listo (lo guarda hasta ese aviso o 12 meses como máximo) según la <a href="%s/privacidad.html">política de privacidad</a>.</label>'
                '<button type="submit" data-goatcounter-click="mvp-%s">%s</button></form>') % (KEY, slug_, cta, S, S, slug_, "Avísame" if "gratis" in cta else "Quiero que me avisen")
        inner = '<h1>%s</h1><p>%s</p><ul>%s</ul><p><small>En preparación. Apúntate y te avisamos cuando esté listo; sin compromiso de compra.</small></p>%s' % (html.escape(t), html.escape(d), lis, form)
        os.makedirs("m/" + slug_, exist_ok=True)
        open("m/%s/index.html" % slug_, "w", encoding="utf-8").write(page(t, d, "m/%s/" % slug_, inner))
        links += '<li><a href="%s/m/%s/">%s</a></li>' % (S, slug_, html.escape(t))
    open("m/index.html", "w", encoding="utf-8").write(page("Herramientas y plantillas en preparación", "Plantillas y herramientas de Aulabrava que estamos preparando.", "m/", "<h1>En preparación</h1><ul>%s</ul>" % links))
    open("m/gracias.html", "w", encoding="utf-8").write(page("Gracias", "Gracias", "m/gracias.html", "<h1>Gracias</h1><p>Te avisaremos cuando esté listo.</p><p><a href='%s/'>Volver a la tienda</a></p>" % S))
    print("mvps ok", len(MVPS))
try: _mvp_pages()
except Exception as e: print("mvp error", e)

# --- Pagina: informes bajo demanda ---
def _informes_page():
    S = "https://aulabrava-lab.github.io"; E = html.escape
    css = ("*{box-sizing:border-box}body{margin:0;background:#0f1115;color:#ece8df;font:18px/1.6 Georgia,serif}.w{max-width:760px;margin:0 auto;padding:0 22px}a{color:#e8c872}"
           "h1{font-weight:400;font-size:clamp(32px,7vw,54px);line-height:1.1;margin:52px 0 12px}h2{font-weight:400;color:#e8c872;margin:38px 0 8px}li{margin:8px 0}"
           "input,select,textarea,button{font:17px Arial,sans-serif;padding:13px;margin:6px 0;width:100%;border-radius:4px;border:1px solid #555;background:#1a1d24;color:#ece8df}"
           "button{background:#e8c872;color:#111;font-weight:bold;border:0;cursor:pointer}.k{display:block;font:13px/1.4 Arial,sans-serif;color:#a8a396}.k input{width:auto;display:inline}small{color:#a8a396;font:14px/1.5 Arial,sans-serif}"
           "details{border:1px solid #333;border-radius:6px;padding:10px 16px;margin:10px 0}summary{cursor:pointer;color:#e8c872}")
    form = ('<form action="https://api.web3forms.com/submit" method="POST"><input type="hidden" name="access_key" value="%s"><input type="hidden" name="subject" value="Informe bajo demanda"><input type="hidden" name="redirect" value="%s/m/gracias.html"><input type="checkbox" name="botcheck" style="display:none">'
            '<select name="formato" required><option value="">Formato de informe</option><option>Informe de mercado de un nicho</option><option>Comparativa de herramientas de IA</option><option>Resumen de normativa para pymes</option></select>'
            '<textarea name="tema" rows="3" placeholder="Tema genérico (una frase)" required></textarea><span class="k">Tema genérico: sin datos personales ni confidenciales (tuyos ni de terceros).</span><input type="email" name="email" placeholder="Tu email" required>'
            '<label class="k"><input type="checkbox" required> Acepto que Aulabrava use mi email, el formato y el tema para responder a esta petición, la guarde como máximo 6 meses y la trate según la <a href="%s/privacidad.html">política de privacidad</a>. Puedo retirar el consentimiento cuando quiera.</label>'
            '<button type="submit" data-goatcounter-click="mvp-informes-bajo-demanda">Pedir un informe</button></form>') % (KEY, S, S)
    body = ('<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Informes de investigación bajo demanda | Aulabrava</title>'
            '<meta name="description" content="Dinos qué necesitas saber. Preparamos un informe claro, con fuentes, en PDF."><link rel="canonical" href="%s/informes-bajo-demanda/"><style>%s</style></head><body><div class="w">'
            '<h1>Informes de investigación bajo demanda</h1><p>Dinos qué necesitas saber. Preparamos un informe claro, con fuentes, en formato PDF.</p>'
            '<h2>Tres formatos</h2><ol><li><b>Informe de mercado de un nicho:</b> quién compra, quién compite, huecos y 5 ideas de producto.</li>'
            '<li><b>Comparativa de herramientas de IA para una tarea concreta:</b> límites del plan gratuito, pros y contras, recomendación.</li>'
            '<li><b>Resumen de normativa para pymes:</b> qué obliga, a quién, pasos, con enlaces a la fuente oficial.</li></ol>'
            '<h2>Pide el tuyo</h2>%s<p><small>Sin pago ahora. Te contestamos por email si podemos prepararlo y cuándo. Los plazos dependen del tema.</small></p>'
            '<h2>Ejemplos resumidos</h2>'
            '<details><summary>Muestra 1: mercado de planificadores para opositores</summary><p>Compran quienes estudian por su cuenta y pagan por ahorrar tiempo de organización. Hay academias (caras), plantillas sueltas (baratas, sin soporte) y apps genéricas. Huecos: planificación por convocatoria y calendario de repasos. Ideas: plantilla por oposición, calendario de repasos, simulacros con registro de fallos, agenda semanal y checklist de inscripción. Para validar: volumen de búsquedas, precios y quejas en reseñas. Es un ejemplo resumido.</p></details>'
            '<details><summary>Muestra 2: comparativa para resumir PDFs largos con IA</summary><p>Criterios: tamaño máximo del archivo, límites del plan gratuito, idioma, privacidad y exportación. Cada dato se comprueba en la web oficial de la herramienta el día de publicación del informe; sin dato comprobado, no entra en la tabla.</p></details>'
            '<details><summary>Muestra 3: registro de actividades de tratamiento (RGPD, art. 30)</summary><p>Es una lista de los tratamientos de datos personales de tu negocio. Con menos de 250 empleados hay una excepción, salvo que el tratamiento pueda entrañar riesgo para los derechos de las personas, no sea ocasional o incluya datos sensibles; en la práctica casi siempre se aplica la obligación. Contenido: finalidad, categorías de datos y de personas, destinatarios, plazos y medidas de seguridad. Pasos: listar tratamientos, anotar base legal y plazos, revisar proveedores, guardar y actualizar. '
            'Fuentes: <a href="https://eur-lex.europa.eu/eli/reg/2016/679/oj?locale=es">Reglamento (UE) 2016/679 en EUR-Lex</a> y <a href="https://www.aepd.es/preguntas-frecuentes/2-tus-obligaciones-como-responsable-del-tratamiento/7-registro-de-actividades-de-tratamiento/FAQ-0249-estoy-obligado-a-elaborar-un-rat">AEPD</a> (consultadas el 30/11/2026).</p></details>'
            '<p><small>Los informes son orientativos y no sustituyen asesoramiento legal, fiscal ni profesional. Cada informe cita sus fuentes y la fecha de consulta. Responsable: Aulabrava. Datos, finalidad, conservación y derechos en la <a href="%s/privacidad.html">Privacidad</a></small></p>'
            '</div><script data-goatcounter="https://aulabrava.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script></body></html>') % (S, css, form, S)
    os.makedirs("informes-bajo-demanda", exist_ok=True)
    open("informes-bajo-demanda/index.html", "w", encoding="utf-8").write(body)
    print("informes ok")
try: _informes_page()
except Exception as e: print("informes error", e)


# --- SEO post-proceso (idempotente): og:*, canonical, JSON-LD, titulos, sitemap ---
import base64 as _b64
_OG = "iVBORw0KGgoAAAANSUhEUgAABLAAAAJ2BAMAAAC9bmZvAAAAMFBMVEXs6N/r597e29PLyMHoyHLjxHDTv4rEr3illWqHellnXkdIQzYwLighIR8UFRgPERXQp+HOAAAqAElEQVR42u2de5Qc1X3nP9XdM5LDZrc0Iwnb2U1aEiR2sidpYUnEm5yTFmJk/Mi6eRofr89KgAGbHAfMwzEixyJBxkfC8ez6GIMRSI5xkM0IjTdRAhokTXbXG0vo0c7u8RqEUOdklwB6UBsHG2a6q/aPurdeXT0PSe1opO/nn+mpqlt1u++n7+93b1V1OQFCnH4K+giExBISS0gsISSWkFhCYgkhsYTEEhJLCIklJJaQWEJILCGxhMQSQmIJiSUklhASS0gsIbGEkFhCYgmJJYTEEhJLSCwhJJaQWEJiCSGxhMQSEksIiSUklpBYQkgsIbGExBJCYgmJJSSWEBJLSCwhsYSQWEJiCYklhMQSEktILCEklpBYQmIJIbGExBISSwiJJX7WlCZePaBPSHTgvGH1WOJM67EY0UckcnnjY8qxhJJ3IbGEkFhCYgmJJYTEEhJLSCwhJJaQWEJiCSGxhMQSEksIiSUklpBYQkgsIbGExBJCYgmJJSSWEBJLSCwhsYSQWEJiCYklJJY+AiGxhMQSEksIiSUklpBYQkgsIbGExBJCYgmJJSSWEBJLSCwhsYSQWEJiCYklhMQSEktILCEklpBYQmIJIbGExBISSwiJJSSWkFhCSCwhsYTEEkJiCYklJJYQEktILCGxhJBYQmIJiSWExBISS0gsISSWkFhCYgkhsYTEEhJLCIklJJaQWEJILCGxhMQSQmIJiSUklhASS0gsIbGEkFhCYgmJJYTEEhJLSCwhJJaQWEJiCSGxhMQSEksIiSUklpBYQkgsIbGExBJCYgmJJSSWEBJLSCwhsYTEEkJiCYklJJYQEktILCGxhJBYQmIJiSWExBISS0gsISSWkFhCYgkhsYTEEhJLCIklJJaQWEJILCGxhMQSQmIJiSUklhASS0gsIbGEkFhCYgmJ9TPgG05EY/KtF0Qb/5xaUGJNhBdXqDzpxq2GOtxzT6zAOzWxnMk39hXJzymxxhzHcZxC/8mUjXXqmcLWcae2UC149ov1vOlP6idR9g+fWTz1CvW8+JBVy1ULnv1iPWX+Nk6irLPyb6YeCineNGhe1dSCZ71Yrc2nIBaMm79Ti6ReW1AUZ6tYTSvU8EkVf91OJUxp64ZC4Tkj1p72Ed50eGlawc3I66jHOvvF2m1fHD6p4tPrg4y8BYl11ovVtPl0cpppGnjTEcs3GpbUgGe9WG96pyZWYzrpuH/6x7TiDBVrZ9v4bnqMmvpUpiOWowY868VaG70KTqZ40JiOKoF6rHNFrPF63J3UT6J8y0TSnqkdzfztUwOe7WK9lZMuTavHmlZwO2H+LlADnu1ibU0M6E5GrOml40fM35oa8CwXKxiEgk2zhk8mlE6rPlZdVw14los1XodZtpm9UwiFU7sOxpNY54hYrwJLy+afk5l6PzCt4GZ7rLIa8CwX6yngtosy+dJ0mF4fNGoqX1EDnt1i+YNQrDqnINa0+iB7Rkfzo2e7WOMNmOX2ZBLxrvVYvtm6R+13lov1ArA06kBO5n4KM5J0phTcpjfpJWauWE8Bt0b7spFqOoNCU6QwtR7r9CaI4kwVqzUIxVq8r+mLNb3gNi6xzg2xmh7MTgzSTkKsaQW36U16iRkr1jPAEqCaTpimEwo7iHXs4SWL+i9Ysn7Ig+Bx55fCpQeSmf6OJQsv2NBZ5R1L+i54IHWoHfe9Z+GiJe99ZDdwdHFhyglhfl1EpyadkEuDqXArsDsIgkGzz19PrvzH+FizooU/Nkt+x/z/U/P/v0jtt/W1aPahf8Pxr0SbW3E3BUHrKwC866ApUo+P9htBEPjfBHhbYp/Pf8aud35z1/MVikGwmXh/hosWLly4cOHC3ZPX5Zzlnz484erTIdY4UAyCuIVSeozGTR038A/Mki9nRPuN1H7vTX4D+oDPhyuswNsC/z+bl78apJ0z0v45AOfF+3w6OTpwyjAr3p3dfRD4btr7CeoisfI5HaHwTWB2cnYzNUOaiFJxoLOXJ9gSh3OmsVpLP5/cz4l4cy8q/b1Pm5c//HJ6VcjYxzPx/r9f5mXGooVEDSMr7dVh+yevi+hejrUVuAPiy6P8DkcodJwPtW1bS+Tz6+ptR3JTAhQq4x+PVt0d/inGG9cI7vfSSf7zv9u2y2RWF5/krKRTvwnqIron1iA4VRshktMBAHz80NfsaHFRthuL5kO9TA8GbP98+5HKqUmvHp6Iu8M3wzj8Hw49tDhq+f+7Nu1A8zIv7wPY8EfZL0TpuVtTG3Wui+he8j4GzA6CIAjetI31enqLfySbshihivZ/YwBxtvxKaMPbh44/9xUrhvN6lNMBvC152Sq/kB0YbPJvTWdyfpgnOesPvBj9Bgm/mNjh7LjKbyWTxQnqohyre8n73wP/OtEaKT9SQ7UvR0vKmWGi7bmORIOwcMmsg0EQBN93Ux6OmY3P+0ZSrEjSv7OpvfWcbeGK/xn+d08QBEHz3oTsfjmzC1ujX5+0LhKre8n7TuD2dFzNRJxGNnrY3+TLFihGW/ywDuBsqQAsIzUvbyNW+fdT0/92+HnQhsIt6XTIDxOyd/4xQHFVIqtzjCzJc1G3AsyZtC6iazlWsNamWHEi3MgXy+000W5Fi+5sNhK8o5YapDnplHqWx6ydL9jOLroBzVr9b+wCk8kZP76a0Q9gFankLb18wrqIrok13oBZlXSHk5l69zKpett9gW1nlUMJ+Gru5jYlOkDx6UsufNqWeSkzMDjfahKe2TZ+vK2WM1wo538hwu/LhHURXRPreeDCTJd0JL3JcLKBkyL1dTqjE0owu5bbwb0UzzFU4XzbMR3PHG1rNMYD4CehH+vyelGbym9Ofxl6y5PWRXRNrF3AdZlpqOPpYJkNdDTN3wUderCxUIJlmemLRZl+ZfZnAK6w8TQTCgeh+Mj+QbvXR0nlVtFcWFLw19NilSavi+jAKf9eiz8IhVomO0/fZW+viSm0zUTWMq1lG9iEt3szu3MzYt3lAvxK2labgft1is9W+bHpXJphxzbbzYTnVCaeuA1kM+GJ9UnqIrrVY403YFY582mnr3pvjx7ZbD5zZ7MfDvdmV6NkKuWh7ZKKt4XfDTc1AvAjAwpDVXiPeY//Oyx1X2a40JOb6xk9105eF9EtsfYAF9h/Fmd6oE75blasg+nWGg/Xz83OXrjpocG7w/8L6dQ7luPdNaDXRK2nEul4W1ZXbOtpmx7Mqk5eF9EtsXYD0ZUofZngl+4HFmWHiVHozLTWM+Gf2zvMg9ko9hWzeFVqL5EchceNMy7R78LNquSOQ+0limNRDcfskGSSuoguidVKplhRxpa8LCpO1d22YWIlv7XMmblKvoc2ivVWczuPqLd8dwWgWKFG9LtwxQ69aC3KywxbrUwT10V0S6xxL3FvfYep98NtaYmXSbrSPVYzbN5iNethOX/Sy80NvM59tj9ziX4XbklWv4VpTazhwSAUa5PXRXRLrGeApdF/+VPvbdEjnTm39WDmHF9vdrrC6TDplRbLZtezavaoZaJpeRs1o+GCmy9Wsw5vdyevi+iWWGuB29r3NpwnlttpmJi5s9n0LlG+nPlRtkl6LHs0O/H04aAadTxR7p4dLlyUqfePMJeYTVIX0SWxmvVkmIjP6aSm3m3gq3QaJlpVTGvVU1GqbfNmdiyQ/vk1G1ZvS6WC2QCWSZWsJ3ZS/yk7lTpJXUSXxHqTZIoVdx6pqXcb6Np6rPxThfbS+VUdOrgT2Y4qPWeZm12/lolo2V60kI6QzUETCSeri+jEKc68bwV+kvMhBzl9SE/bMHFh7qSSfXZKOZto9+dGsexFOkbj9EMrdmW/RsPpXjSj+CueiYST1UV0p8eKb3DJkJx6b7Xlu9lbJ9JndPxOkXNB3hAyuyD/Zv1GVgcvvZWN4WYi61EzJpy0LqI7YjXrnWYhciRrn3ivZVprYTJsxWbYxKfaYZDpJceUuTfr24gW6ZB9tIW91C/8PZPmIMwuT6UuojtivdJpRXLqvfMZnXJmhqCa/K+n0+bDHcRyOidBttOsdZTdJFHhDOkrnj2pOFldRHfEeqpjjKy391gLyY1dba3VFjkzibaXGYGmc7jcYZs/2YRHeiJra3Q2YbK6iK6I5Q92XJXosTqe0Yny67RojWzN0uO89gc05fZYuWKVO/aiCxL7aq21kXCyuojuiNVspG6ZSt6n04i3ansSYZRfl3NbazTbSwwnc6gcc7zkgmZb/5jndtvlegsTx/qpB3cylbqI7oiVvCo5s7vheFn2dvooAStlW6scpzmJxsycRWlPooaTQ768m/XbF7bNhdksan84JjSRcLK6iO6I9RSJS2bSH/gROmZUbX1O1Fpucm1f1sOeDlHMFl+QO+JMpUrlbPVq2c/BDy/YmJ3uHTvVRXRFrNYgFNLj7iijPt7eqpVOmXMrN/vulGi3PaDJFl/VOQnyJs3BE2L9tBGdV5+sLqIrYjW9xFXJmSZITL0PZ+eCsr/0mJ54Dybp4Noe0OTnjSnTobCjWFHti5WobluhMMiU6iK6IlbqquRMbPHbWjWOHkGmz5mktTIetkUxU9ycCx/O9o+5DLf1azUb6/y1iQtNJ6mL6IpY29pSrPazNHlndHZl+pxJWivzi6NtXdLR8E9veog48USTlxmXRooF9fFGfMnNZHURHTmFk9DNweRVyZkuwPfcjv3R2kyfk26ttge0vpQ2qS2J2pUcFLbdrJ8qE3Vy7YM7u7vG34Ez2B7Qc+siutFjZS+ZSbVPPPXeNoqLHsbqTthaXjYfqnVIj8yCRflHy+tvsheAQXyp30trozHh5HUR3RBrJ9lZrGSMaHSMHj/Khs381nq9Q6I9moli/uZkPzjhsC16ZEZOVmcde7KRvNZ6krqIboi1lsxlmqkG9bL5btQfPdYWfVL/2z2cyO7JzY9iJviZ3D2/xzLHjn5NJufXvwux9s692XfToS6iG2KN1+1FS0my90fEjWg3HbMJTHRaJL+1bK/S2pzyrm2K0pxFmp3WOP+nFaxYe9vffeLlrGq2XIe6iG6I9WpeihXv70g237Vsaevc0jME2YfT/YOxwcy9tnVJ5kdllqT7Fjd3rGp2FXw6k1gBxbjEsrb+t0NdRDfE2kniNr32UHg820uYhhv//bbOLT1DYPcwZhY/mh6/tiVRYQdoB3L5jyG30mwyu7bDh0TXlLiU+d62d9OhLqILYgWDeSlWvD8/m5aYv0942VbLzBDYGSg/zNLfWpvec/aiczPGtAO5Rm6PZWfMXgz/fJGciLbKvpgd6zZJXUQXxBqvp278ivZX7jQFFAa8sd+PDtnh5/yiPQymJcjcrrogPcZcmtG4nDtWfSvtR0q/6PWFOe8mvy6iC2I9n5ti5U29Gw4DtD7rRSlMocMQrZbMsF9dm6npgUwUC8eYhf804XxATzL5DiI/UltFP9D9R4mFE9dFdEGsXeTM9ySaws+O9f7Bg+DBwegEb9SNZCeV7GDxzWFoXhbtuC/XHDPGfLstNJrpakyybV+sAbavzcmr4urMTqZnE9dFnH6x/EHMT1ZniEJhPSNW64MHj3310/ZHYBIrsnc2X2L3cO2uF79Qj6TIv/nLjDHtL4t2uBCvZGv18j0vPfPxyJfUCcWe9kg4WV3EREn4yT1A4E06/IZ+NH+1qf2xcgDObvu7/l/O/OD/72Qvbw5Zn97cdjfhc+TGQjVmJx9ElloQpJ8XZtZuztnK/jbWttxLrXProgcInP4HCOwhmpPM77GirqU3vf6d1SCzZfbO5lIqjEW/RuumJr34PQD/C+FR7ieTr2Xf1iWp/5bl5eCmyKxableXWxdxukNh66H/CPz0vVu9zIoXH4ra5T7z2NNi+niPt93ZkE3GCmuTBX7LTa2Ozsp8791DR15cF276jluzkxzZYdu7Un58N28rc6lf5hr+ieoiTncofNqmSSxan1z+6u2pXfc/lnpODgC/HT9E6VceOZIKbovW70o/bhVg9us2RL1razLWpVp/W9uTW38x7yGwlj+xN0YX1h9JbLK2PRJOXBeFwtP9kKbE13h2bn5lCJ+X+l8TS95+JG586N+WFs/57eRDkQCcTbFKznt3x5lQRtbOzxkLUg9oAnhHoqL9j2TysGzeOFFdJNbpzrGGO4RSL3dO671x4Cg+kcpZjmdKmZFk4ZvRkn+3KtG3/k0Dep4uZ2vzq/8tft12D2O0USRI8c+SNfh0Jjt8R7Y3nKAu4nTnWF6H8o3cOa1S1DbFJ6vpOfkK6UdumRmHX7Nn6971eJuo7zv0lXSG8+7v5dSgLQkq2IdBF9anThc4mQT/j7MFJ6qLOL1itdpVaOvJkuO+D5i57HcNXZ5eXyyT/sUj01rO3eFJyHelO7hwden34oeoQuHu/+FORSzOf8INvepwI2T4sv06oAnrIjriBBOuHhg5LQOE72w4UZh3/VVTb4zWxq83Flx7Q6cCwf6XXhp6/XVnzo1Ll095n3t3PFaY94XO24/Ngl/4P9Ouy7nKGx8b/mcXS5x7Yul0qjiDJkiFkFhCYgmJJYTEEhJLSCwhJJaQWEJiCSGxhMQSEksIiSUklpBYQkgsIbGExBJCYgmJJSSWEBJLSCwhsYSQWEJiCYklhMQSEktILCEklpBYQmIJiSWExBISS0gsISSWkFhCYgkhsYTEEhJLCIklJJaQWEJILCGxhMQSQmIJiSUklhASS0gsIbGEkFhCYgmJJcRMF+v5a4dn9P4BXhkY+KB0OrPECjYef2Qm7x+ArXCVdIopnULZ7YMA3PKB8Ks66y9Ocj/NOq1uvsdu7x+gOczFq6XT6emxepYD/QOVwlUuOEuuPOkehe42fLf3D3CM0g2y6TT1WCsHdsPNVbjp365l1v0nvR8Hit18j93eP8BW56aybDpdOZYPuAAN6D8FuSvdbfhu7x9oDl9ck0ynUyynAuDBKXxfnRv6P9Fx5VsDg6dQw7cGBifZ/ymy7v2hWD23y6XTFgoJrJinJha/sqXzumdPac9h6Yn2f4o91WgvALP/Uiqdxh4rKZbbpcR79FT2fGqlp5SzO3KoK2I5AEG9a2I166ey51MrPQV2SqxuiHXYiNXi1ELhBBzCKf9zlZ5CkjlMnxw6/TlWw4gZYBtw71Bj6dXl5vuh+PTRDS9/dBB+6/PffupTVdjxbGPRwp//0dp1o/RuP/rI3668jr1Df//ZCt/aDLfUosJ8dZiev/Sf3Fq8qdoaGiK4etZfQHPjrsJFC/Z/EXY821jYt6waubP1QGHBwoUrtrcf6g/D0h8N99/cuKuwYFE42RRc49G7/ZlHL7zThWj7e2y1H4+XrY06P1OB762Ft/0XWDfq7HhuxOPlgTVVjg3tKg5cB2MfhI+tOvRkfdkdAMHIs40l15Sh7T0n1qUqJrFsatVnxArH83vugR0/eNxZsROntb4+e26ljrvnUVx4+kuwbx8fZNEotNbXefKKsTXwpW8y1/Uox4XpB4KHtsED1dZGgCI0P1eHEUrw/Q2wn/m2Ckfv9uD4vtKKnEOZ0uH+W5+rw/EfGLFWbIXnH2DvptuIt4+qnVgWeWUrUKrU6QPqFNm7G6DC0U95sKWvhlOpw2t3ezyzpArBE5tg5Affov09J9alKqZQaMWqJHOt5gN89F5eqxf/wMU5VKdw8b3wL7dCmbEvOZ98qAplrgGeqUPzwAbgGLyvglOOC/MRF57fBox5vX8FvSPfhYfr8x++Dwr4W7ns29dHmZP/dW/+19eBQ86hTOlw/4fqpfUPVkxGVPgEsBEYgXj7qNqJZfatRhW4+DaoQMvD4ZZb4ZYR1/+61/NwLfg69NwG/gYP2AS8sImPfpXXNtP+nhPrUhWTWKnBoBVrh9d73XsIGrQ8+O7nKos5COPnf6XoBhs4/4pFZXDxIfjT9TU49PITYXpWp+AmCvsePHrZEy5Bw+751WHnzoUXgUOzXry+7xrXivXCqHPngsXgkHcoU7pOwWUnyxZfuNqJhx3jL3/NpdkgsX1U7cSykLgCHAHXvuXwA3hhlBsXXsn4KByBsf+1/jY4Af5Geq+7sMIQ7e85sS5dMYkFUIdvDQwMDPxu2ICtTSyJ2s0//5Kyiwd/d8dCh/FRrjftEMD4xYsrsPMTcysEHr6HkyzsQ/OHt8+tmtcFYIjeStiWPo5LoWJ7kq1mRYG8Q4Wlw/03mAOL7Nv1gTsvqBLUM1ULq51YFhJXgAaUw7lh8zrYSk+NPhiFBuy8afGlYZSuczVOmSbt7zmxLl0xiQX4Xno/Rz2Ws8+0qLOKcpkGzKdQYIRSFRo4YfNcDvBGFXBs88eFAwjCmXKXAC6C5jCXgg/9+LTqMKds5ye5FALoo8OhLrJyNtgPTl/cY/VWqICX3D6qdmJZeJy4AkY3K3OxzPgoc8GB/eDBT2oADgzhVMGlVW9/z4l16YpJrPBr7zw5MjIyUguT+J04FUYpVQlgHpRdPJwaBYdRihA0KEIAPWU8GAC7wMkULtXAwylzHFxoQgVOQIUCwRB8KpqfpALHYTF5hzqeiFpljo7SuzkWa4nJoNJVC6udWBaKFVcAD6dC6GxQx4EX4RJwwMe8rQD68EcphcG00faek+vSFZNYZuLdjZP4oE7RfX6UpeZj59eq4Ve68BfNOnNtTGrBXFMkXBBAIVN4nhl20QAXduJUTXJTgD2PRTXYj1OxWU/OoRqJzqVMa30jOQPnhoEuub2tdnKZnQe1FQjrFe7At8ldGQKTdTo1aEGFlkch/Gza33NyXbpiEiuRs5vo0KpT2HsP8z5juwrMVxpaUCVuh8WJ0AM+9CULHw4DmBcnNHVKGE2KLmzZFCd5RdesyDtUlA71wWIYv9tLzMC5YcMmt7fVTi4zx4kqYHRrxDlcHDHx6xTLxkA/ccVH9j0n16UrJrHizJogbCYfxtZ48+6yTU3cNsfTI6kyeBRc05ecgEp7YT8edhlnPHAprobgO42owaMVHQ7l2gi2zIWjjyXGs+XwSMntbbWTyxLfj+RxvGjU6Y9SdBPJgbXuRVicPlz8npPr0hWTWAltfM8GA2fJTQ9WaBfroG2pYuxKwfYlR2wbmcJeSg2nEs4Z2YC7sgJN02UlV+QfKo6UpeuBHV5qosSDcnJ7W+3ksuxxzIl3D8oE0G/988Gxrz1w7ZiyEb1OvOfkunTFJFb4+TsmJBqx3nn/VW78DY0vfwg/tpYJCJRpYXKaBTaSZQv7UDQJTZCMe6W7XNiXisV1im7uocJ0yOjyvtXQGo1CoRPm4eXk9rbayWX2DdrjmG66gVMOcylTCStZuJKKlcfDqbS95+S6dMUkVuKMjg/FMHiVozWOFcuOo13bEXg4ZdMax02EoJwubDRdbLsKcKJug3nrwmmoiJZNvLOHijuaMuBcWwMTQ82Ar0HJbataproGJ3GcxeA3KLipLfbD4rg7i4Jjq07RbX/PiXWpikksY8CCVBJPnPsU7Ze+Em8chg87sC9APQpImcKuyXOiPQemSPND8MurbBcSJFK9vEMRi7V9lMKNti8yGbhvqmm3j6qdXBYPVMI6mwkQz8zJuom3XjWdXJiSubZypfb3nFhnK+Y/9DO4+XGGiNVIn9EJP/W43bDpjW2pejyqCrMrm+kU3URhMxSvJ9SwN9o4YVd1eaIbCeBE4kxL6lCRWEWXBtDjpsezLY8V7VVL7yNRopVI8J+MBwcFO/4tVczMQwsK5jvHcVjR/p4T62zFxrf+DG5+nDk9Vhlsy1KAJvDC5nigbtUrQ4Ox0XhUZecaKePXcZKFg/SwK9yxDxvBIQiStS5Ai2DIDPrbDhXYKQAHvLCvKieHHYdwau1VS+8jW4Gwzxv/RvzaqeJDs87S9LhjbniCh2Kt/T0n1tmKHYfxhsRKzDLAkXA3RWg+emLHmiPZCS5YBDsOb3DNaZaC7V8aOGUTydoKe1DGgebBZwsVmo/t+S70E7QasM1GrEKF1mN7v5vo/VKHCkuH+/cOwLhno2UARYJtzC9nqhZWO7HMHsdWABeePb7+UiiEc7fHRhfTavAcziXp0z1FlwO0hplbbn/PiXWJigVnk1incD2W78U3f/UBxdowW7ZQWt1+k0U/jN/c81ujRZtkh/1R4oxOW2EPp4wDrbucJZU6T3DVEBVOtB654egw9t7Yap0nWL0p6gnShwpL/wY4BI0fP/U736YnFuu8g6+NOjdkqxZWO7EsDLlxBVgAr15b+sYIfeDC97//zo0EW//9l7m4mhh39EGxtvnogR95xTty3nO8LqrYmJJ30zYPfw744kb2fnEY/mH9KFwNUPxs2WQTdlAO9NTAudGltSGeYijje7Tu9gIY29BeuE5wd71UA+ZxNTB/NewZbrD3xjXe/FWmEgPA+b8U9wTpQ4WlAxjb4NP62rXbnBvjMzpH73qAy6qp7aNqJ5aFxBVgHuDc5MIrjzEAOLWe23j6U96826P324JXHoWPuM3PbnI+UqH9Pcfroor1rpZYYY49dBA4vo1DOz0IRoD565bPWfoHVZtNJE/j3ri8/9oaBCMcNlMMYRAM9rkBBLvbCrc8eA5uXN6/8qtu7w1zlq4Djg3/5p0r5vSvXGcr0XvHnGX3JXqC9KHC0v8Kgt3F+69aPGfJzbV42LFiTv9HPpPe/kQ0sEzsIzxOVAF67lg89+ZaAK2/pveGOUs+eTnvv2FO/8ovuNH7PQitYSg9uHzOkptXhx6n33O8Lq7YNfGZobMBJ5hw9cDImf8WvrWZDZVpF1lTPcPehv++0l/NJHPe+Nhwt0aFZwje9L/qXtfuKjp5WsxVKDxD+DMvjGvT/mWGRpdvCzsZRrhSYp0hBHXi+fPpTZQUz7T38sKm+bWzSazSTK68dx7Qwl4sP52JkjPu5oU1/3T/2eTVDM+xhoDncKb7VU9cwnfGcOH9lbNKrJndY726cUXzy8yfbpMEZ6BYXwCJdaYwh29/G0p3TLPY2AMwtn5ZFSGxcrn5ggMHCu8ZmG6HdXQ3BCO/rMaXWJ0SxJUrT6bYL4yo3ZW8C4klhMQSEktILCEklpBYQmIJIbGExBISSwiJJSSWkFhCYgkhsYTEEhJLCIklZgIz65p3/4tvmF+audqD3u3Z9flLhXqsSXht997h8NWllbx7A/OXinO5x/rWZmBDBbYPAu/8Ru5GO6FeA+Cmtz6U86XIXyrO5R5r3nJgFJi3Amfp5fkbeVA3LxO/654gf6k4h3uslZfuhp23wrJlrUOd7jd34x9zj39+L0n+UnEu51g+4YN8od7RjRWxN0eSv8Iekb9UnMtiBcB4HfC9jm7MX76sFkdFNzdWSiyJlRGrFmZQfmc3CnevSyhUzhWrrEaVWKlQ6CyHXUAwJTcklsSaGieKF8CxaYhVdKe6VJzLYh1xSi7NBvhTciP/1x49zY/O+OmG4BqP3u3PPHrhne72QXq3w9Ve7/Z1o/RuP/rI3668jr1Df//ZCsDeocbSq8uw49nGwr7w986a74dbavzkw9wSZeNOoTocjK7ihHFjx7ONRQt//kcXbmb2n8MX6qVvfMCcsNk71LigESrU3LircNGC/V9MLxUzWawVW+H5B9i76bbwOTRBZTRg0Si01td58oqxNfClbwJ77oEdP3ic72+A/cwPS1fqePDj6AmC4DksH2bXKo6Ebjz9Jdi3jw/2hzMR7utFZ/luCsALa+C5sLNtfq4OI5TSS8VMDoWFTwAbgRHeFz6S7S4crgGeqUPzwAbClKn5AB+9l9fq/lYu+/b1ZsRXug0acP6qeATYKBAmWZ4DMPYl55MPVaE8EIp1E07pduiD1iNcvGV1eFLw4fr8h+8Lny+XWCpmdI4VwPjLX3NpNpwKrTo4FPAh+NP1NTj08hPhhOcOr/e69xA0mvXi9X3XuEakftgPuHGi7l1E0aXp4RWAYAPnX7GoDG7RpQUU3QItWAB76sUb+q+CPnh12Llz4UXgpJaKmS2WD9x5QZWgHj59i4AVBDB+8eIK7PzE3AqBR2uT+Rl2H8elUDEihU8cxStVrKYNl2KVYJRGHzA+yvVmvrNCUIeWN9c8734b88r4sACG6DWPGUwuFTO+x+qthI8KLIMHPlUCcC4HeKMKOC5HPZazD1yfVh3mlKPjBkAjyvF8z4UKbMNbAIxQqpqHzZehAS0uDx/M1qyzAk5AmeYwl4IP/cmlYuaLtcQ05GJowL6eCgH0lPFgwDzkZidOhVFK1QLBEHzKFC66+NAavTLu/1xYAseChguMUrSPJgmtfbFUCzuwo1AxJwWbUDEnnhNLxQwX6zC4piH74QCMzoUWzAUPKuGDRYI6Rff5UZZSgD2PRYWdCq0GTacaa1qGErROeGVo1plrH00SWrttrplX302xYh4BvROnamxKLBUzXKyGeQY95mnczdEr4KARwamEDxZp1SnsvYd5n6HowpZNUekyNHi2J4pcgVOGYpXWLlxoQdU+mqQI+xkfvdI8tKthnuxLmTolW4/EUjHDxfKMHbhhKv5CqWYXehTc8BHLPoyt8ebd5VJcDcF3Gra0Cw1/80AcWAsuUIWDuHA88Tj4AvgcKtXCyBjUzbPInXL0EjexVG16FojlGpOKLj6759qFQT20gT4CcJbc9GAFWFmBZtRlLYZG8/9FkZDjDsAS2OdU4KAVq2jy/G02MrbCszZ1ivalB5XEUjHzQ6FTsU+br9A6PHwl5onaLXDMI7YDeOf9V7kApbtc2GdL98OB5+xT5YF6AaAIgYlpQAsWQ8HFHx+90kTGsBdreeFLQpvcxFIxw8UyT5NsUHKhDIeKVRuMwmY+DmX8RNYzb104eWUP7A8nHjQYzreXqlGVXNtvORVaI6UaYWyNRqSOmQ5L2BRo4v0sECscspnnm5ZhZ8m1toUG1M0QLUyrmh+CX15FkDhws748KxaVyA0vysXLsGkuKbHsEweD3KViRvdYtr9YASyA+lWxbdBn0q0CHLeNDombbwourZ5qQqx+AFYkxTJquuBdGR5xsdnVS6bmASbuppaKGd1jgQOHwueb9oNTjRaG98p4UKYATeCFzUGQPp5TIfXYdnMHRSncpAwNxkZDsRZDqWYnzhzw8R+Fi8wAYSM4yaVi5vdYRYJtzC+Hu+kpR9EqnABv4JQpQvPREzvWHAlaDdiWGLWV4YpkYHVDsSr0AYtgx+ENLk4ltHYudmBQdGlu+04DXAoVmo/t+S70J5eKmS/WeQd3jDo3mN0MmIU2CIbpVrEGWz6y4Z9Wn2g9cmTvMFcmxCrVkv2fUaKCcWn85u9VQg8LhMU8cHFq8OBjqyG07ol7roRKcqmY4WIdhqN3PcBlVYCi61SNWAtM1+J7tO72uBqg+Nlyg703rvHmryKeyIojof/w3WxZ74VJlgv01MC50aW1AXCMgh48PMylwMWXwDOjXA3MXw17UkvFzBarASvm9H/kM6ajCa9/OWwm3p0yPgT7XOavWz5n6R9U+c07V8zpX7kuLl9kRSzW0EGOP+uG81suwI3L+6+tQTACFN25Np0/5nH+DXNW3g4c8+i9Yc7SdcCx4eRScSbgBBOuHuj8lNtvbWZNNKoL7vq5e6d55FdWbVHcmsG88bHh7vRYXvKEb2pKamrsLMkrhcLcUJg44ftcckpqSrSGr9KnL7FyBoUNO3XwEAS7l06n7NhaOPbjmj59idWOH52iOwHjf335NKVkaJ4iocTKEys693KwwZOJyxSmEgZPMD58pT78s5mTvmE1upLA9w6+tvmWaZU90jq+pVeRUGLlpUkPwNj6ZVXweZDzp2dJY+xa52599gqFORzdDcGIB7DcWXbfNG12+2+u6rM/qzn5CVJxbtO1CVIhJJaQWEJiCSGxhMQSEksIiSUklpBYQkgsIbGExBJCYgmJJSSWEBJLSCwhsYSQWEJiCYklhMQSEktILCEklpBYQmIJIbGExBISS0gsISSWkFhCYgkhsYTEEhJLCIklJJaQWEJILCGxhMQSQmIJiSUklhASS0gsIbGEkFhCYgmJJYTEEhJLSCwhJJaQWEJiCSGxhMQSEksIiSUklpBYQkgsIbGExBJCYgmJJSSWEBJLSCwhsYSQWEJiCYklhMQSEktILCEklpBYQmIJIbGExBISSwiJJSSWkFhCSCwhsYTEEkJiCYklJJYQEktILCGxhJBYQmIJiSWExBISS0gsISSWkFhCYgkhsYTEEjOO0iTrB/QRiXzOU48lfvY4gT4DoRxLSCwhsYSQWEJiCYklhMQSEktILCEklpBYQmIJIbGExBISSwiJJSSWkFhCSCwhsYTEEkJiCYklJJYQEktILCGxhJBYQmIJiSWExBISS0gsISSWkFhCYgkhsYTEEhJLCIklJJaQWEJILCGxhMQSQmIJiSUklhASS0gsIbGEkFhCYgmJJYTEEhJLSCwhJJb4GfP/AYo4SN+vro/+AAAAAElFTkSuQmCC"
def _seo_post():
    S = "https://aulabrava-lab.github.io"
    open("og.png", "wb").write(_b64.b64decode(_OG))
    td = datetime.date.today().isoformat()
    TITLES = {"index.html": "Aulabrava: herramientas gratis para autónomos, pymes y Navidad",
              "opositores/index.html": "Planificador de oposiciones 2027 gratis: calendario de estudio | Aulabrava"}
    TOOLS = {"suscripciones", "opositores", "navidad", "papa-noel", "mi-ano", "reto-ahorro-52-semanas", "presupuesto-navidad", "menu-navidad", "amigo-invisible", "nochevieja", "reyes", "bingo-navidad", "cuenta-atras", "adviento", "compra-navidad", "felicitacion-empresa", "licitaciones", "ayudas"}
    n = 0
    for root, dirs, files in os.walk("."):
        if root.startswith("./.git") or root.startswith("./premium"): continue
        for fn in files:
            if not fn.endswith(".html"): continue
            p = os.path.join(root, fn)[2:]
            try: s = open(p, encoding="utf-8").read()
            except Exception: continue
            if "noindex" in s[:3000] or "<head>" not in s: continue
            o = s
            if p in TITLES:
                s = re.sub(r"<title>[^<]*</title>", "<title>" + TITLES[p] + "</title>", s, 1)
            m = re.search(r"<title>([^<]*)</title>", s)
            title = m.group(1) if m else "Aulabrava"
            m = re.search(r'<meta name="description" content="([^"]*)"', s)
            desc = m.group(1) if m else title
            url = S + "/" + (p[:-10] if p.endswith("index.html") else p)
            add = ""
            if 'rel="canonical"' not in s:
                add += '<link rel="canonical" href="%s">' % url
            if 'property="og:title"' not in s:
                add += ('<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:type" content="website"><meta property="og:url" content="%s"><meta property="og:image" content="%s/og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">') % (title, desc, url, S)
            top = p.split("/")[0]
            if "application/ld+json" not in s:
                ld = None
                if top in TOOLS and p == top + "/index.html":
                    ld = '{"@context":"https://schema.org","@type":"WebApplication","name":%s,"url":"%s","description":%s,"applicationCategory":"UtilitiesApplication","operatingSystem":"Web","inLanguage":"es","offers":{"@type":"Offer","price":"0","priceCurrency":"EUR"}}' % (json.dumps(title.split(" | ")[0]), url, json.dumps(desc))
                elif top in ("t", "s", "provincias", "a") and not p.endswith("index.html"):
                    hub = {"t": "Ayudas por territorio", "s": "Ayudas por sector", "provincias": "Ayudas por provincia", "a": "Ayudas"}[top]
                    ld = '{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Aulabrava","item":"%s/"},{"@type":"ListItem","position":2,"name":"Radar de ayudas","item":"%s/ayudas/"},{"@type":"ListItem","position":3,"name":%s,"item":"%s"}]}' % (S, S, json.dumps(title.split(" | ")[0]), url)
                if ld: add += '<script type="application/ld+json">' + ld + '</script>'
            if add: s = s.replace("</head>", add + "</head>", 1)
            if s != o:
                open(p, "w", encoding="utf-8").write(s); n += 1
    # sitemap: sin duplicados, con lastmod
    try:
        sm = open("sitemap.xml", encoding="utf-8").read()
        locs = []
        for u in re.findall(r"<loc>([^<]+)</loc>", sm):
            u = u.replace("/ayudas/pymes/index.html", "/ayudas/pymes/")
            if u not in locs: locs.append(u)
        for extra in ["/kit/", "/m/", "/informes-bajo-demanda/"] + ["/m/%s/" % x[0] for x in MVPS]:
            if S + extra not in locs: locs.append(S + extra)
        urls = "".join("<url><loc>%s</loc><lastmod>%s</lastmod></url>" % (u, td) for u in locs)
        open("sitemap.xml", "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + urls + "</urlset>")
    except Exception as e: print("sitemap", e)
    print("seo ok", n)
try: _seo_post()
except Exception as e: print("seo error", e)
