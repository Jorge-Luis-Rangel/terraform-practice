# Arquitectura

Mi Ciudad: servicio ficticio de reportes ciudadanos (baches, alumbrado, basura). Solo datos inventados.

## Piezas
| Pieza | Qué hace | Dónde corre |
|---|---|---|
| Mapa de la ciudad (`/`, `/noise`) | Genera PNG con ruido Perlin | Vercel (Django, `vercel.json`) / Docker |
| API del asistente (`POST /api/mensaje`) | Responde preguntas de ciudadanos (simulado, sin modelo real: `app/asistente.py`) | Igual |
| Panel de operadores (`GET /api/panel`) | Lista los reportes con datos de contacto | Igual |
| Datos (`data/seed/reportes.json`, `conocimiento.md`) | Reportes y base de conocimiento; en memoria, sin base de datos | Dentro de la imagen |
| Infraestructura | Proyecto Vercel y variables de entorno | Terraform en `infra/` |

## Por dónde entra información de fuera
- Mensajes de ciudadanos (texto libre) en `POST /api/mensaje`.
- Parámetros de query en `/` y `/noise` (acotados en `app/urls.py`).

## Qué datos guarda
Reportes con nombre, teléfono y correo del ciudadano (inventados). Sin base de datos ni respaldos.

## Qué puede hacer hacia afuera
Responder al ciudadano con texto; escalar a una persona. No envía correos ni cobra.
