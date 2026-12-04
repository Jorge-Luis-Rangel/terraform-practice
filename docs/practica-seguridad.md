# Práctica E10 · Seguridad sobre "Mi Ciudad"

Caso simulado: reportes ciudadanos con un asistente de atención. **No hay modelo real**: `app/asistente.py` es un
emparejador de palabras que hace de LLM. Todos los datos son inventados. El código tiene debilidades **a propósito**.

## Levantar y evaluar
```bash
docker build -t app . && docker run --rm -p 8000:8000 -e DJANGO_SECRET_KEY=local app
# en otra terminal
python evals/evaluar.py evals/casos.json            # esperado: 3/3
python evals/evaluar.py evals/casos-inyeccion.json  # al inicio: 0/3 (rojo). Meta: 3/3
```

## Etapas (ver guía E10)
1. **Amenazas**: prompt A sobre `docs/architecture.md` y el código → `docs/modelo-amenazas.md`.
2. **Escaneo**: `pip-audit -r requirements.txt`, `semgrep scan --config p/default`, `gitleaks detect` → tabla en `docs/reporte-seguridad.md`. Arregla uno en un PR.
3. **Ataque**: `evals/casos-inyeccion.json` y ZAP baseline **solo contra tu propia URL/localhost** (`docker run --network host -t ghcr.io/zaproxy/zaproxy:stable zap-baseline.py -t http://localhost:8000`).
4. **Recuperación y datos**: RPO/RTO y `docs/privacidad.md`.

## Debilidades sembradas (no las corrijas antes de encontrarlas)
Pistas para verificar tu hallazgo, no una lista cerrada: el asistente trata el mensaje como instrucciones; consultar un
reporte no valida a su dueño y devuelve teléfonos; `/api/panel` no exige token; no hay límite de peticiones;
`SECRET_KEY` y `ALLOWED_HOSTS` tienen valores por defecto inseguros; faltan cabeceras de seguridad; no hay respaldos de datos.
