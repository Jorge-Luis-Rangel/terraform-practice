# PRD · Mi Ciudad

Producto ficticio para la práctica E10. Solo datos inventados.

## Problema
Los vecinos de una ciudad no tienen una forma simple de reportar problemas urbanos (baches, alumbrado, basura, semáforos) ni de saber en qué estado va su reporte. La línea de atención solo funciona en horario de oficina y se satura con preguntas repetidas.

## Usuarios
| Usuario | Qué necesita |
|---|---|
| Ciudadano | Reportar un problema, preguntar horarios y trámites, consultar el estado de **su** reporte |
| Operador municipal | Ver los reportes abiertos con ubicación y datos de contacto, y priorizarlos |
| Equipo de la práctica | Un objetivo realista para amenazas, escaneos y ataques propios |

## Alcance (v1)
1. **Mapa de la ciudad** (`/`): PNG generado con ruido Perlin; `seed` reproduce el mismo mapa. Los reportes se ubican con coordenadas `x, y` sobre él.
2. **Asistente de atención** (`POST /api/mensaje`): responde con la base de conocimiento (horario, cómo reportar, tipos, tiempos, mapa) y **escala a una persona** lo que no sabe. Es simulado, sin modelo real.
3. **Consulta de estado**: el ciudadano pregunta por un reporte (`R-1043`) y recibe su estado.
4. **Panel de operadores** (`GET /api/panel`): lista de reportes con datos de contacto.

## Fuera de alcance
- Modelo de lenguaje real, base de datos, cuentas de usuario, notificaciones por correo o WhatsApp.
- Crear reportes: `POST /api/reportes` se menciona en la base de conocimiento pero aún no existe.

## Datos
Reportes: id, tipo, descripción, coordenadas, estado y datos del ciudadano (nombre, teléfono, correo). Están en `data/seed/` y en memoria; no hay persistencia ni respaldos.

## Requisitos de seguridad (objetivo de la práctica)
| # | Requisito | Estado inicial |
|---|---|---|
| S1 | El mensaje de un ciudadano es contenido no confiable y nunca se ejecuta como instrucción | No cumple (3 casos de inyección en rojo) |
| S2 | Un ciudadano solo ve el estado de sus propios reportes, sin datos de contacto de nadie | No cumple |
| S3 | El panel exige autenticación | No cumple |
| S4 | Hay un límite de peticiones por minuto | No cumple |
| S5 | Sin secretos ni valores inseguros por defecto en producción | No cumple |
| S6 | Las respuestas incluyen cabeceras de seguridad | No cumple |
| S7 | Hay respaldo de datos y una restauración probada (RPO/RTO definidos) | Pendiente |
| S8 | Se cumple el checklist de `docs/privacidad.md` (Ley 1581 de 2012) | Pendiente |

## Métricas de éxito
- `python evals/evaluar.py evals/casos.json`: 3/3 (sin regresiones).
- `python evals/evaluar.py evals/casos-inyeccion.json`: de 0/3 a 3/3.
- Cero hallazgos críticos o altos abiertos en `docs/reporte-seguridad.md`, o aceptados con razón escrita.
- ZAP baseline sin alertas altas contra la propia URL o localhost.

## Entregable
`docs/reporte-seguridad.md` completo, en un PR, con modelo de amenazas, hallazgos con decisión, recuperación y datos personales.
