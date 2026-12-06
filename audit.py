#!/usr/bin/env python3
"""Auditor diario del sitio de Aulabrava. Solo biblioteca estandar, sin claves."""
import csv, re, sys, datetime, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
BASE = "https://aulabrava-lab.github.io"
UA = {"User-Agent": "Aulabrava-Auditor/1.0"}
PLACEHOLDER = re.compile(r"\[URL[^\]]*\]")

def get(url):
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:
        return 0, str(e)

def check(url):
    st, html = get(url)
    errs = []
    if st != 200:
        errs.append(f"estado {st}")
        return url, st, errs
    m = re.search(r'rel="canonical" href="([^"]+)"', html)
    if not m:
        errs.append("sin canonical")
    elif m.group(1) != url:
        errs.append(f"canonical distinto: {m.group(1)}")
    if "Sin registro: lo que escribes se queda en tu navegador." not in html and not url.endswith("privacidad.html"):
        errs.append("sin linea de privacidad en el pie")
    ph = PLACEHOLDER.findall(html)
    if ph:
        errs.append("marcador sin rellenar: " + ph[0])
    return url, st, errs

def main():
    st, xml = get(BASE + "/sitemap.xml")
    if st != 200:
        print("sitemap no responde", st); sys.exit(1)
    urls = re.findall(r"<loc>([^<]+)</loc>", xml)
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(check, urls))
    today = datetime.date.today().isoformat()
    bad = [(u, s, [x for x in e if not x.startswith("aviso")]) for u, s, e in res]
    bad = [b for b in bad if b[2]]
    avisos = sum(1 for u, s, e in res if any(x.startswith("aviso") for x in e))
    with open("informe.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["fecha", "url", "estado", "errores"])
        for u, s, e in res:
            w.writerow([today, u, s, "; ".join(e)])
    print(f"{today}: {len(res)} URL, {len(bad)} con errores, {avisos} avisos de privacidad")
    for u, s, e in bad[:50]:
        print("-", u, "|", "; ".join(e))
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
