#!/usr/bin/env python3
"""Pie de privacidad en cada pagina publica y limpieza de precios en los recuadros a la tienda. Idempotente."""
import os, re
KEY = "Sin registro: lo que escribes se queda en tu navegador."
ALT = "Sin registro: nada sale de tu navegador."
GC = " Visitas contadas de forma anónima (GoatCounter, sin cookies)."
# Orden 06/12 (auditoria de Calidad): el pie dice lo que la pagina hace de verdad.
TXT_A = KEY                                   # guarda en el navegador (localStorage)
TXT_B = ALT                                   # tiene campos pero no guarda ni envia nada
TXT_C = "Sin registro."                       # pagina de lectura sin campos
TXT_IA = "Sin registro. La búsqueda con IA envía lo que escribes a un servicio de IA nuestro para responderte."
TXT_IA_LS = "Sin registro. Tus marcas se guardan en este navegador. La búsqueda con IA envía lo que escribes a un servicio de IA nuestro para responderte."
TXT_CONT = "Sin registro. Tus ajustes se guardan en este navegador; la clave solo si marcas «recordar». Al generar, tu texto y tu clave se envían al proveedor de IA que elijas."
TXT_SERV = "Sin registro. No guardamos nada: el mensaje se prepara en tu navegador y solo sale si lo envías tú por correo."
TXT_SHARE = "Sin registro: nada sale de tu navegador salvo lo que compartes tú."
LIST_SHARE = {"navidad","reyes","amigo-invisible","menu-navidad","papa-noel","cuenta-atras","mi-ano","contador","felicitacion-empresa"}  # Calidad 06/12: paginas con boton de compartir
LIST_A = {"finiquito","presupuesto-navidad","reto-ahorro-52-semanas","compra-navidad","propositos-2027","adviento","cuadrante-turnos","gastos-escolares","control-horas","gastos-compartidos","regalos-reyes"}
LIST_B = {"navidad","reyes","felicitacion-empresa","menu-navidad","papa-noel","cuenta-atras","bingo-navidad","mi-ano","suscripciones","cobra-tu-factura","cuota-autonomos","contador","prueba-tu-idea","menu-aleatorio","calculadora-raciones","amigo-invisible"}
WORKER = re.compile(r"todolisto-ia\.marcos-iatools\.workers\.dev")
AIPROV = re.compile(r"api\.anthropic\.com|api\.openai\.com|generativelanguage\.googleapis\.com")
INPUT = re.compile(r"<(?:input|textarea|select)\b")
def base_text(path, s):
    rel = path.replace("\\", "/").lstrip("./")
    top = rel.split("/")[0]
    if rel.startswith("contestalo/herramienta"): return TXT_CONT
    if top == "servicios": return TXT_SERV
    if top in LIST_SHARE: return TXT_SHARE
    if top in LIST_B: return TXT_B
    if top in LIST_A: return TXT_A
    ls = "localStorage" in s or "sessionStorage" in s
    if WORKER.search(s): return TXT_IA_LS if ls else TXT_IA
    if ls: return TXT_A
    if INPUT.search(s): return TXT_B
    return TXT_C
# Orden 06/12: el recuadro de la Agenda (producto publicado) se queda sin precio.
PRECIO = re.compile(r"(Agenda imprimible con planificador semanal, hábitos y gastos), por 5 €\.")
PRECIO2 = re.compile(r"(PDF imprimible con soluciones), por 4,49 €\.")
# Orden 06/12 (Calidad, opcion a): planes Radar sin cifras.
PLAN = re.compile(r'<div class="pr">(?:15|30) €<small> /mes(?: \(precio de lanzamiento\))?</small></div>')
OPT = re.compile(r"(Básico|Profesional) \((?:15|30) €/mes\)")
def limpia(s):
    s = PLAN.sub('<div class="pr">Precio de lanzamiento por confirmar</div>', s)
    return OPT.sub(r"\1", s)
def block(s, base):
    txt = base + (GC if "goatcounter" in s else "")
    return f'<div class="pvl" style="text-align:center;padding:12px 16px;font-size:.9rem;line-height:1.5">{txt}</div>'
PVL = re.compile(r'(<div class="pvl"[^>]*>)(.*?)(</div>)', re.S)
n = m = skipped = ch = 0
for dp, dn, fn in os.walk("."):
    dn[:] = [d for d in dn if d != ".git"]
    for f in fn:
        if not f.endswith(".html"):
            continue
        p = os.path.join(dp, f)
        s = open(p, encoding="utf-8", errors="surrogateescape", newline="").read()
        o = s
        s2 = limpia(PRECIO2.sub(r"\1.", PRECIO.sub(r"\1.", s)))
        if s2 != s:
            m += 1
            s = s2
        if "</body>" in s and "noindex" not in s and 'http-equiv="refresh"' not in s.lower():
            base = base_text(p, s)
            full = base + (GC if "goatcounter" in s else "")
            if PVL.search(s):
                s = PVL.sub(lambda mo: mo.group(1) + full + mo.group(3), s, count=1)
            elif KEY in s or ALT in s:
                s = s.replace(KEY, base).replace(ALT, base)
            else:
                i = s.rfind("</footer>")
                i = i + len("</footer>") if i >= 0 else s.rfind("</body>")
                s = s[:i] + block(s, base) + s[i:]
                n += 1
        if s != o:
            if s != o and PVL.search(o) and n == 0:
                pass
            open(p, "w", encoding="utf-8", errors="surrogateescape", newline="").write(s)
            ch += 1
        else:
            skipped += 1
print(f"linea de privacidad: {n} paginas nuevas; paginas cambiadas: {ch}; precios limpiados: {m}; sin cambios: {skipped}")
