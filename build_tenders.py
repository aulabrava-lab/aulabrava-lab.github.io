import json, urllib.request, html, datetime, os, collections, re, unicodedata
KEY = "ec8566a2-997e-42ec-95de-10b1a513db5e"
SITE = "https://aulabrava-lab.github.io"
BASE = SITE + "/licitaciones"
today = datetime.date.today()
def post(page):
    body = json.dumps({"query": "organisation-country-buyer=ESP AND notice-type=cn-standard AND deadline-receipt-tender-date-lot>=%s" % today.strftime("%Y%m%d"),
        "fields": ["notice-title", "publication-date", "buyer-name", "deadline-receipt-tender-date-lot", "publication-number", "main-classification-proc"],
        "limit": 250, "page": page}).encode()
    req = urllib.request.Request("https://api.ted.europa.eu/v3/notices/search", body, {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=60))
notices = []; total = 0
for p in range(1, 5):
    try:
        d = post(p)
    except Exception as e:
        print("api error", e); break
    total = d.get("totalNoticeCount", 0)
    notices += d.get("notices", [])
    if len(notices) >= total: break
if not notices: raise SystemExit("no data")
CPV = {"45": "Obras y construcción", "72": "Informática y software", "79": "Servicios a empresas, consultoría y formación", "71": "Ingeniería y arquitectura", "50": "Mantenimiento y reparación", "90": "Limpieza, residuos y medio ambiente", "34": "Vehículos y transporte", "33": "Material sanitario", "30": "Equipos de oficina e informática", "15": "Alimentación", "55": "Hostelería y restauración", "80": "Educación y formación", "85": "Servicios sanitarios y sociales", "60": "Transporte", "39": "Mobiliario", "64": "Correos y telecomunicaciones", "92": "Cultura y ocio"}
def pick(d, k="spa"):
    if isinstance(d, dict): return d.get(k) or next(iter(d.values()), "")
    return d or ""
items = []
for n in notices:
    t = pick(n.get("notice-title")); t = t.split(" – ", 2)[-1] if " – " in t else t
    buyer = pick(n.get("buyer-name")); buyer = buyer[0] if isinstance(buyer, list) and buyer else buyer
    dl = sorted(set(x[:10] for x in n.get("deadline-receipt-tender-date-lot", []) if x))
    cpv = (n.get("main-classification-proc") or [""])[0][:2]
    items.append(dict(id=n["publication-number"], t=re.sub(r"\s+", " ", t).strip(), b=str(buyer), dl=dl[0] if dl else "", pub=n.get("publication-date", "")[:10], cat=CPV.get(cpv, "Otros")))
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
<section id="planes" style="background:#f7f9fe"><div class="w"><h2>Planes</h2><p class="bd">Estamos empezando. Los planes de pago abren cuando haya lista de espera suficiente: apuntarte no cuesta ni compromete nada, y los primeros tendrán precio de lanzamiento.</p><br><div class="g"><div class="p"><h3>Gratis</h3><div class="pr">0 €</div><ul><li>Resumen semanal</li><li>Tu zona y tu actividad</li><li>Enlace oficial</li></ul><a class="b o" href="#alerta">Empezar gratis</a></div><div class="p h"><span class="tag">Preventa</span><h3>Alerta diaria</h3><div class="pr">19 €<small> /mes (lanzamiento)</small></div><ul><li>Aviso el mismo día</li><li>Filtro por categoría, zona e importe</li><li>Recordatorio antes del plazo</li></ul><a class="b" href="#espera">Suscribirme (lista de espera)</a></div><div class="p"><h3>Informe de oportunidades</h3><div class="pr">49 €<small> pago único (lanzamiento)</small></div><ul><li>Contratos abiertos para tu actividad</li><li>Qué piden y cómo presentarte</li><li>Entrega en 3 días</li></ul><a class="b o" href="#espera">Reservar informe</a></div></div></div></section>
<section><div class="w" id="espera"><h2>Lista de espera de los planes de pago</h2><p>Déjanos tu email y te escribimos cuando abra. No se cobra nada ahora.</p>{form("f2", "Lista de espera: alerta diaria o informe", '<select name="interes" required><option value="">Me interesa</option><option>Alerta diaria (19 €/mes)</option><option>Informe de oportunidades (49 €)</option><option>Las dos cosas</option></select>')}</div></section>
<section style="background:#f7f9fe"><div class="w"><div class="g"><div><h2>Próximos plazos</h2><ul class="ls">{"".join(li(i) for i in items[:12])}</ul></div><div><h2>Por categoría</h2><ul class="ls">{catlinks}</ul></div></div></div></section>
<section><div class="w"><h2>Qué puedes comprobar tú mismo</h2><p>Aún no tenemos opiniones de clientes porque acabamos de empezar. Cada licitación enlaza a su anuncio oficial en TED y los datos se actualizan cada día automáticamente.</p></div></section>''' + foot
write("licitaciones/index.html", idx)
pages = ["licitaciones/"]
for k, v in cats.items():
    p = f"licitaciones/c/{slug(k)}.html"; pages.append(p[:])
    write(p, head(f"Licitaciones abiertas: {k} | Radar de licitaciones", f"Licitaciones públicas abiertas de {k.lower()} en España.", f"c/{slug(k)}.html") + f'<section><div class="w"><h1>Licitaciones abiertas: {html.escape(k)}</h1><p>{len(v)} contratos con plazo abierto. Fuente: TED.</p><ul class="ls">{"".join(li(i) for i in v[:80])}</ul></div></section><section style="background:#f7f9fe"><div class="w"><h2>Recibe las nuevas por email</h2>{form("c"+slug(k)[:8])}</div></section>' + foot)
for i in items[:400]:
    p = f"licitaciones/l/{i['id']}.html"; pages.append(p)
    write(p, head(i["t"][:90] + " | Radar de licitaciones", f"Licitación {i['id']} en TED: {i['t'][:140]}", f"l/{i['id']}.html") + f'<section><div class="w"><h1>{html.escape(i["t"])}</h1><p><b>Organismo:</b> {html.escape(i["b"])}<br><b>Categoría:</b> {html.escape(i["cat"])}<br><b>Publicada:</b> {i["pub"]}<br><b>Plazo de presentación:</b> {i["dl"] or "ver anuncio"}<br><b>Nº de anuncio TED:</b> {i["id"]}</p><p><a class="b" href="https://ted.europa.eu/es/notice/{i["id"]}/html" rel="nofollow noopener" target="_blank">Ver anuncio oficial</a></p><p class="bd">Resumen automático a partir de datos públicos de TED. Requisitos, importe y plazos exactos: en el anuncio oficial.</p></div></section><section style="background:#f7f9fe"><div class="w"><h2>¿Te avisamos de contratos parecidos?</h2>{form("l"+i["id"].replace("-", ""))}</div></section>' + foot)
urls = "".join(f"<url><loc>{SITE}/{p}</loc></url>" for p in pages)
write("licitaciones/sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
print("ok", len(items), "licitaciones", len(pages), "pages")
