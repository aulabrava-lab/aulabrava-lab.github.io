#!/usr/bin/env python3
"""Anade una linea de privacidad al pie de cada pagina publica. Idempotente."""
import os, re
KEY = "Sin registro: lo que escribes se queda en tu navegador."
GC = " Visitas contadas de forma anónima (GoatCounter, sin cookies)."
def block(s):
    txt = KEY + (GC if "goatcounter" in s else "")
    return f'<div class="pvl" style="text-align:center;padding:12px 16px;font-size:.9rem;line-height:1.5">{txt}</div>'
n = skipped = 0
for dp, dn, fn in os.walk("."):
    dn[:] = [d for d in dn if d != ".git"]
    for f in fn:
        if not f.endswith(".html"):
            continue
        p = os.path.join(dp, f)
        s = open(p, encoding="utf-8", errors="surrogateescape", newline="").read()
        if KEY in s or "</body>" not in s or "noindex" in s or 'http-equiv="refresh"' in s.lower():
            skipped += 1
            continue
        b = block(s)
        i = s.rfind("</footer>")
        if i >= 0:
            i += len("</footer>")
        else:
            i = s.rfind("</body>")
        s = s[:i] + b + s[i:]
        open(p, "w", encoding="utf-8", errors="surrogateescape", newline="").write(s)
        n += 1
print(f"linea de privacidad: {n} paginas actualizadas, {skipped} sin cambios")
