#!/usr/bin/env python3
"""Pie de privacidad en cada pagina publica y limpieza de precios en los recuadros a la tienda. Idempotente."""
import os, re
KEY = "Sin registro: lo que escribes se queda en tu navegador."
ALT = "Sin registro: nada sale de tu navegador."  # Orden 06/12 Calidad: /amigo-invisible/
GC = " Visitas contadas de forma anónima (GoatCounter, sin cookies)."
# Orden 06/12: el recuadro de la Agenda (producto publicado) se queda sin precio.
PRECIO = re.compile(r"(Agenda imprimible con planificador semanal, hábitos y gastos), por 5 €\.")
PRECIO2 = re.compile(r"(PDF imprimible con soluciones), por 4,49 €\.")
# Orden 06/12 (Calidad, opcion a): planes Radar sin cifras.
PLAN = re.compile(r'<div class="pr">(?:15|30) €<small> /mes(?: \(precio de lanzamiento\))?</small></div>')
OPT = re.compile(r"(Básico|Profesional) \((?:15|30) €/mes\)")
def limpia(s):
    s = PLAN.sub('<div class="pr">Precio de lanzamiento por confirmar</div>', s)
    return OPT.sub(r"\1", s)
def block(s):
    txt = KEY + (GC if "goatcounter" in s else "")
    return f'<div class="pvl" style="text-align:center;padding:12px 16px;font-size:.9rem;line-height:1.5">{txt}</div>'
n = m = skipped = 0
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
        if not (KEY in s or ALT in s or "</body>" not in s or "noindex" in s or 'http-equiv="refresh"' in s.lower()):
            i = s.rfind("</footer>")
            i = i + len("</footer>") if i >= 0 else s.rfind("</body>")
            s = s[:i] + block(s) + s[i:]
            n += 1
        elif s == o:
            skipped += 1
        if s != o:
            open(p, "w", encoding="utf-8", errors="surrogateescape", newline="").write(s)
print(f"linea de privacidad: {n} paginas; precios limpiados: {m}; sin cambios: {skipped}")
