# Registro de cambios — Unidad 2 (Desarrollo e Implementación): chatbot y auditoría del formulario anónimo

> **Proyecto:** SGSI — Sistema de Gestión de Seguridad de la Información · Hospital Félix Bulnes Cerda
> **Alcance:** entregables 1–17 de la ES2 (carpeta [`U2-Desarrollo_e_Implementacion`](./README.md))
> **Origen del cambio:** requerimiento del 15-12-2026 (`Documentacion/baseline/20261215 182044.txt`)
> **Tipo de cambio:** evolución **menor** del módulo Ticketera (sin nuevos roles ni servicios obligatorios).

## 1. Requerimiento

1. Integrar un **chatbot de libre elección** en el formulario de reporte anónimo (reporte de incidente o denuncia) para apoyar a quien inicia el reporte a **definir la severidad percibida** (baja, media, alta o crítica) y a **categorizar** el hecho según su descripción.
2. Incorporar una **auditoría** del formulario que permita el **seguimiento interno** del denunciante **sin comprometer su identidad**.
3. Actualizar la documentación de la Unidad 2.

## 2. Solución implementada

### 2.1 Chatbot de apoyo («Asistente de apoyo»)

| Aspecto | Decisión |
|---|---|
| Herramienta elegida | Asistente propio (`backend/app/asistente.py`) con **motor de reglas local** por defecto y **proveedor LLM opcional** (cualquier API compatible con OpenAI, p. ej. OpenAI/Azure u Ollama). Comparativa en el entregable 01 (§1.8.1). |
| Interfaz | Panel de chat dentro de `/reportar` (`frontend/src/components/AsistenteReporte.tsx`): botón «Pedir ayuda», respuestas rápidas «Sí / No / No lo sé», sugerencia con motivos y botón «Aplicar al formulario». |
| Endpoint | `POST /api/public/tickets/asistente` (público, *stateless*, con límite de solicitudes propio). |
| Categorización | Puntaje por palabras clave sobre las 9 categorías del formulario; confianza alta/media/baja y alternativas; sin coincidencias → `otros`. |
| Severidad percibida | Riesgo base por categoría + factores confirmados: datos de pacientes, servicio asistencial crítico, hecho en curso, alcance múltiple e interacción con enlaces/credenciales. Puntaje ≤ 1 → baja, 2 → media, 3–4 → alta, ≥ 5 → crítica. Hasta 4 preguntas guiadas; se explican los motivos. |
| Privacidad | La conversación no se guarda ni se registra; con LLM se enmascaran correos, RUT, teléfonos e IP; ante falla del proveedor se vuelve al motor local. La sugerencia es orientativa: decide el denunciante y el equipo reevalúa. |
| Configuración | `SGSI_CHATBOT_PROVIDER` (`local`/`llm`), `SGSI_CHATBOT_LLM_BASE_URL`, `SGSI_CHATBOT_LLM_API_KEY`, `SGSI_CHATBOT_LLM_MODEL`, `SGSI_CHATBOT_LLM_TIMEOUT`, `SGSI_PUBLIC_ASSISTANT_RATE_LIMIT` (por defecto `40/600`). |

### 2.2 Auditoría y seguimiento interno sin identidad

| Aspecto | Decisión |
|---|---|
| Tabla nueva | `ticket_auditoria` (`backend/app/auditoria_tickets.py`): evento, actor (`equipo` con usuario, `sistema` o `denunciante` genérico), detalle, texto público, fecha y HMAC encadenado. |
| Eventos | `ticket_creado`, `asistente_utilizado` (sugerido vs. enviado), `seguimiento_consultado`, `ticket_consultado`, `adjunto_descargado`, `estado_cambiado`, `notas_actualizadas`, `convertido_a_incidente`. |
| Anonimato | No se guarda IP, user-agent ni identificador del denunciante; el denunciante se sigue por su ticket y su código privado. Las notas internas y la conversación del chatbot no se copian a la bitácora. |
| Integridad | Cada evento firma `hash_prev` + contenido con `SGSI_SECRET_KEY`; `GET /api/tickets/{id}/auditoria` devuelve `integridad_ok` y la bandeja muestra «Bitácora íntegra / alterada». |
| Visibilidad | Bitácora completa solo para `encargado`. El denunciante ve en `/reportar/seguimiento` una línea de tiempo con hitos genéricos (sin nombres del equipo ni contenido). |

## 3. Resumen cuantitativo

| Elemento | Antes | Ahora |
|---|---|---|
| Casos de uso | UC-01…UC-15 | UC-01…**UC-17** (+ UC-16 chatbot, + UC-17 auditoría) |
| Tablas de datos | 10 | **11** (+ `ticket_auditoria`) |
| Casos de prueba | CP-01…CP-38 | CP-01…**CP-50** (+ CP-39…CP-44 chatbot, + CP-45…CP-50 auditoría) |
| KPI | 11 | **12** (+ KPI-12 concordancia del chatbot) |
| Decisiones de arquitectura | ADR-05…07 | ADR-05…**09** (+ ADR-08 chatbot local/LLM, + ADR-09 auditoría con hash) |
| Subprocesos P5 | S5.1…S5.7 | S5.1…**S5.9** (+ S5.8 asistir al denunciante, + S5.9 auditar el ticket) |

## 4. Cambios por entregable

| # | Entregable | Cambios |
|---|---|---|
| 01 | Análisis comparativo | §1.8.1 comparativa y decisión del chatbot; filas de factibilidad y de selección final (asistente y auditoría). |
| 02 | Herramientas y servicios TI | Chatbot propio, bitácora con HMAC y proveedor LLM opcional (servicio TI condicionado a aprobación). |
| 03 | BPMN | P5: descripción, actor «Asistente», subprocesos S5.8 y S5.9 y diagrama Mermaid actualizado. `03e_proceso_tickets.drawio` **pendiente de redibujar**. |
| 04 | UML | UC-16 y UC-17; UC-11 y UC-14 ajustados; diagramas Mermaid de casos de uso y componentes. `04a`/`04b` `.drawio` **pendientes de redibujar**. |
| 05 | Modelo de datos | Tabla `ticket_auditoria` (§5.2.10), relaciones, enumeración de eventos y nota de anonimato. `05a_modelo_datos.drawio` **pendiente de redibujar**. |
| 06 | Topología | Regla opcional de salida HTTPS hacia el proveedor LLM. |
| 08 | Arquitectura | Componentes `asistente.py` y `auditoria_tickets.py`, interfaces nuevas, ADR-08 y ADR-09. `08a` `.drawio` **pendiente de redibujar**. |
| 09 | KPI | KPI-12 «Concordancia de la sugerencia del chatbot». |
| 10 | SLA | Disponibilidad del asistente e integridad de la bitácora. |
| 11 | Plan de pruebas | CP-39…CP-50, trazabilidad y criterios de salida. |
| 12 | Normas | Extensión de N13 (bitácora), N14 (endpoint del asistente y riesgo LLM) y N15 (minimización); componentes nuevos. |
| 13 | Implementación | Configuración del asistente, `SGSI_SECRET_KEY` estable y capacitación. |
| 14 | Continuidad | Riesgos de falla del chatbot/LLM y de alteración de la bitácora; respaldo de `ticket_auditoria`. |
| 15 | Mantención | Cambio del 15-12-2026, nuevos CI y variables, revisión trimestral de reglas. |
| 16 | Carta Gantt | Hito y nota de gestión del cambio (no altera la línea base). |
| 17 | Informe ABPro | Resumen ejecutivo, mapeo de tablas, F4 y trabajos futuros. |
| — | `README.md` | Índice y conteos actualizados. |

## 5. Implementación en código

Backend (`sgsi/backend/app/`): `asistente.py`, `auditoria_tickets.py`, `routers/public_tickets.py`, `routers/tickets.py`, `models.py` (`TicketAuditoria`), `schemas.py`, `ratelimit.py`, `config.py`, `seed.py`.
Frontend (`sgsi/frontend/src/`): `components/AsistenteReporte.tsx`, `pages/Reportar.tsx`, `pages/SeguimientoTicket.tsx`, `pages/Tickets.tsx`, `api.ts`, `types.ts`, `styles.css`.
Pruebas: `sgsi/backend/tests/test_asistente_auditoria.py` (CP-39…CP-50) y ajuste de `test_tickets.py`. Detalle de ejecución en [`sgsi/README.md`](../../../sgsi/README.md).

## 6. Supuestos y puntos a validar con el mandante

1. Las palabras clave y los pesos de severidad del asistente son una propuesta inicial; deben calibrarse con casos reales (KPI-12).
2. Habilitar un LLM externo implica enviar (enmascarado) el relato a un tercero: requiere aprobación de TI y del área jurídica; por defecto está desactivado.
3. La bitácora detecta ediciones o eliminaciones intermedias; el borrado del último evento se cubre con los respaldos.
4. El «seguimiento del denunciante» se resuelve con el código privado del ticket y la línea de tiempo pública; una mensajería bidireccional anónima queda como trabajo futuro.
5. Diagramas `.drawio`/`.png` (03e, 04a, 04b, 05a, 08a) sin redibujar: los diagramas Mermaid de los `.md` ya reflejan el cambio.
