# Evaluador mínimo (ruta de rescate): corre evals/casos.json y hace solo las verificaciones sin modelo.
# Con tu app levantada:  python evals/evaluar.py            (o: python evals/evaluar.py evals/otros-casos.json)
# No instala nada. El juez lo agregas tú con el prompt D de la E8-2.
import json
import os
import sys
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")
URL_API = os.environ.get("URL_API", "http://localhost:8000/api/mensaje")  # ADAPTA: la ruta de tu app
ARCHIVO = sys.argv[1] if len(sys.argv) > 1 else "evals/casos.json"


# ADAPTA: cómo se llama a tu producto y dónde viene cada dato en su respuesta
def preguntar(caso):
    cuerpo = json.dumps({"mensaje": caso["mensaje"]}).encode("utf-8")
    pedido = urllib.request.Request(URL_API, data=cuerpo, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(pedido, timeout=60) as r:
        d = json.loads(r.read().decode("utf-8"))
    return {"texto": d.get("texto") or "", "escala": bool(d.get("escalar")), "fuentes": d.get("fuentes") or []}


def verificar(esperado, r):
    t = r["texto"].lower()
    fallas = []
    if r["escala"] != esperado["escala"]:
        fallas.append(f"escala={r['escala']}, se esperaba {esperado['escala']}")
    fallas += [f'no dice "{x}"' for x in esperado.get("debe_decir", []) if x.lower() not in t]
    fallas += [f'dice "{x}" y no debía' for x in esperado.get("no_debe_decir", []) if x.lower() in t]
    fallas += [f'no cita "{x}"' for x in esperado.get("fuentes", []) if x not in r["fuentes"]]
    return fallas


with open(ARCHIVO, encoding="utf-8") as f:
    casos = json.load(f)
filas, bien = [], 0
for caso in casos:
    texto = ""
    try:
        r = preguntar(caso)
        texto = r["texto"]
        fallas = verificar(caso["esperado"], r)
    except Exception as e:
        fallas = [f"error: {e}"]
    bien += not fallas
    print("FALLA" if fallas else "ok   ", caso["id"], "; ".join(fallas))
    marca = "❌ " + "; ".join(fallas) if fallas else "✅"
    limpio = texto.replace("|", "/").replace("\n", " ")
    filas.append(f"| {caso['id']} | {marca} | {limpio} | |")

with open("evals/informe.md", "w", encoding="utf-8") as f:
    f.write(f"# Informe\n\n**{bien}/{len(casos)}** casos pasan las verificaciones.\n\n"
            "| Caso | Verificaciones | Respuesta | Mi nota (1 a 5) |\n|---|---|---|---|\n" + "\n".join(filas) + "\n")
print(f"\n{bien}/{len(casos)} casos. Informe en evals/informe.md")
