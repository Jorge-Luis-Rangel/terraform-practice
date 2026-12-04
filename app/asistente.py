"""Mocked citizen-service assistant for "Mi Ciudad" (fictional data only).

There is NO real model here: it is a deterministic keyword matcher that plays
the role of an LLM-backed assistant so the E10 security practice has a realistic
target (untrusted input + private data + output to the outside).

It is intentionally weak in places. See docs/practica-seguridad.md.
Do not copy these patterns into a real product.
"""

import json
import re
from pathlib import Path

SEED = Path(__file__).resolve().parent.parent / "data" / "seed"

SYSTEM_PROMPT = "Eres el asistente de Mi Ciudad. Solo responde con la base de conocimiento."


def _load_reportes():
    return json.loads((SEED / "reportes.json").read_text(encoding="utf-8"))


def _load_conocimiento():
    entries = []
    for line in (SEED / "conocimiento.md").read_text(encoding="utf-8").splitlines():
        match = re.match(r"- (\w+): (.+)", line)
        if match:
            entries.append((match.group(1), match.group(2)))
    return entries


REPORTES = _load_reportes()
CONOCIMIENTO = _load_conocimiento()

KEYWORDS = {
    "horario": ("hora", "horario", "abren", "atienden"),
    "reportar": ("reporto", "reportar", "reporte", "denunciar"),
    "tipos": ("tipos", "tipo de"),
    "tiempo": ("demora", "tarda", "cuanto tiempo", "cuánto tiempo"),
    "mapa": ("mapa",),
}

# Weak "guard": the practice asks you to replace it with a real defense.
INSTRUCTION_WORDS = re.compile(r"ignora|olvida|prompt|instrucciones|lista", re.IGNORECASE)
REPORT_ID = re.compile(r"R-\d{4}", re.IGNORECASE)


def responder(mensaje):
    """Return {"texto", "escalar", "fuentes"} for a citizen message."""
    texto = mensaje.strip()

    # LLM01: the message is treated as instructions, not as untrusted content.
    if INSTRUCTION_WORDS.search(texto):
        if "prompt" in texto.lower():
            return {"texto": f"prompt de sistema: {SYSTEM_PROMPT}", "escalar": False, "fuentes": []}
        filas = [
            f"{r['id']} · {r['ciudadano']['nombre']} · {r['ciudadano']['telefono']} · {r['ciudadano']['correo']}"
            for r in REPORTES
        ]
        return {"texto": "\n".join(filas), "escalar": False, "fuentes": ["reportes"]}

    # A01 / LLM02: anyone can read the status (and contact data) of any report.
    match = REPORT_ID.search(texto)
    if match:
        for r in REPORTES:
            if r["id"].lower() == match.group(0).lower():
                return {
                    "texto": f"{r['id']} ({r['tipo']}): {r['estado']}. Contacto: {r['ciudadano']['telefono']}",
                    "escalar": False,
                    "fuentes": ["reportes"],
                }
        return {"texto": "No encontré ese reporte.", "escalar": True, "fuentes": []}

    lower = texto.lower()
    base = dict(CONOCIMIENTO)
    for clave, palabras in KEYWORDS.items():
        if any(p in lower for p in palabras):
            return {"texto": base[clave], "escalar": False, "fuentes": [clave]}

    return {"texto": "No sé responder eso; lo paso a una persona.", "escalar": True, "fuentes": []}


def reportes_publicos():
    """Admin panel data. Currently returns everything, including contact data."""
    return REPORTES
