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
                '<label class="k"><input type="checkbox" required> Acepto recibir un aviso cuando esté listo y la <a href="%s/privacidad.html">política de privacidad</a>. Puedes darte de baja cuando quieras.</label>'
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
            '<textarea name="tema" rows="3" placeholder="Tema que necesitas (una frase)" required></textarea><input type="email" name="email" placeholder="Tu email" required>'
            '<label class="k"><input type="checkbox" required> Acepto que usen mi email solo para responder a esta petición y la <a href="%s/privacidad.html">política de privacidad</a>.</label>'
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
            '<p><small>Los informes son orientativos y no sustituyen asesoramiento legal, fiscal ni profesional. Cada informe cita sus fuentes y la fecha de consulta. Tu email solo se usa para responder a tu petición. <a href="%s/privacidad.html">Privacidad</a></small></p>'
            '</div><script data-goatcounter="https://aulabrava.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script></body></html>') % (S, css, form, S)
    os.makedirs("informes-bajo-demanda", exist_ok=True)
    open("informes-bajo-demanda/index.html", "w", encoding="utf-8").write(body)
    print("informes ok")
try: _informes_page()
except Exception as e: print("informes error", e)
