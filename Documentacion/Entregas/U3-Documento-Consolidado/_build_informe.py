# -*- coding: utf-8 -*-
"""Build the consolidated final report (Informe final) from the U1/U2 content into the U3 template."""
from docx import Document
from docx.oxml.ns import qn
from docx.oxml.text.paragraph import CT_P
from docx.text.paragraph import Paragraph

SRC = "Documentacion/Entregas/U3-Documento-Consolidado/Informe final_2026.docx"
OUT = "Documentacion/Entregas/U3-Documento-Consolidado/Informe final_2026_Completado.docx"

doc = Document(SRC)

# ---------- helpers ----------

def add_runs(p, text):
    text = (text or "").replace("`", "")
    parts = text.split("**")
    for i, part in enumerate(parts):
        if part == "":
            continue
        r = p.add_run(part)
        if i % 2 == 1:
            r.bold = True

def P(text, style="Estilo3"):
    return {"t": "p", "text": text, "style": style}

def B(items, style="Estilo3"):
    return {"t": "b", "items": items, "style": style}

def N(items, style="Estilo3"):
    return {"t": "n", "items": items, "style": style}

def T(headers, rows, style="TABLA INACAP 2019"):
    return {"t": "t", "headers": headers, "rows": rows, "style": style}

def E():
    return {"t": "empty"}

def norm(s):
    return " ".join(s.split())

# ---------- content ----------
C = {}

C["Resumen Ejecutivo (máx. 300 palabras – síntesis completa del proyecto)"] = [
 P("El Hospital Félix Bulnes Cerda, establecimiento público de alta complejidad perteneciente a la Red Asistencial del Servicio de Salud Metropolitano Occidente, ha sido declarado **Operador de Importancia Vital (OIV)** en el marco de la Ley N.º 21.663. En consecuencia, debe demostrar la madurez de sus controles ISO/IEC 27001 y reportar incidentes de ciberseguridad a la Agencia Nacional de Ciberseguridad (ANCI) dentro de plazos legales estrictos. El seguimiento actual de estos compromisos se realiza de forma manual y dispersa (planillas, correos y actas), sin un repositorio único de evidencia ni un canal formal para recibir denuncias."),
 P("El proyecto desarrolla un **Sistema de Gestión de Seguridad de la Información (SGSI)**, materializado como una solución web de tipo GRC, que centraliza nueve módulos funcionales: controles, evidencias, cálculo y visualización de madurez, incidentes, terceros, personas, reportería, administración de usuarios y una ticketera de denuncias y reportes con formulario público anónimo. La solución se construyó con **FastAPI + SQLAlchemy + JWT/RBAC** en el backend y **React 18 + TypeScript + Vite + Recharts** en el frontend, sobre PostgreSQL en producción (SQLite en desarrollo), bajo metodología **Scrum** y una arquitectura monolítica modular de tres capas."),
 P("El cambio de alcance aprobado por el Product Owner el 21-10-2026 incorporó los módulos de Usuarios (administrado en exclusiva por admin_sistema, con baja lógica y auditoría) y Ticketera (formulario público anónimo, bandeja confidencial para el encargado de ciberseguridad y conversión a incidente formal). El 15-12-2026 se añadieron un asistente (chatbot) de apoyo para sugerir categoría y severidad percibida, y una bitácora de auditoría con hash encadenado que permite el seguimiento interno sin comprometer la identidad del denunciante."),
 P("El sistema entrega indicadores medibles (12 KPI) y acuerdos de nivel de servicio (SLA) con disponibilidad objetivo igual o superior al 99 % en horario administrativo, respaldo con RPO ≤ 24 h y RTO ≤ 8 h hábiles, y un plan de pruebas de 50 casos que valida anonimato, control de acceso, límites de solicitudes y confidencialidad. Como resultado, el hospital dispone de una herramienta auditable que apoya el cumplimiento de la Ley 21.663 y de ISO/IEC 27001:2022 y fortalece la toma de decisiones de seguridad de la información."),
]

C["Agradecimientos (opcional)"] = [
 P("Se agradece al Hospital Félix Bulnes Cerda, y en particular al Encargado de Ciberseguridad, Sr. Miguel Godoy, por su disposición como mandante del proyecto y por la información y retroalimentación aportadas durante el levantamiento de requerimientos y la validación de la solución. Asimismo, se agradece al académico guía, Sr. Luis Bravo, por el acompañamiento metodológico a lo largo de la formulación, el desarrollo y la documentación del proyecto."),
]

C["Índice de Figuras y Tablas"] = [
 P("**Figuras**", style="Estilo3"),
 B([
   "Figura 1 — Diagramas BPMN de los cinco procesos de negocio (P1 a P5).",
   "Figura 2 — Diagrama UML de casos de uso (UC-01 a UC-17).",
   "Figura 3 — Diagrama UML de componentes (arquitectura en tres capas).",
   "Figura 4 — Modelo entidad-relación (11 tablas).",
   "Figura 5 — Topología de comunicación (tres zonas de seguridad).",
   "Figura 6 — Diagrama de infraestructura física y lógica.",
   "Figura 7 — Diagrama de arquitectura general de la solución.",
 ]),
 P("**Tablas**", style="Estilo3"),
 B([
   "Tabla 1 — Matriz de trazabilidad de requerimientos (requisito ↔ objetivo ↔ prueba).",
   "Tabla 2 — Registro de interesados.",
   "Tabla 3 — Resumen de indicadores de gestión (KPI).",
   "Tabla 4 — Acuerdos de nivel de servicio (SLA).",
   "Tabla 5 — Matriz de riesgos (probabilidad × impacto).",
   "Tabla 6 — Comparativa de tecnologías y metodologías.",
   "Tabla 7 — Resumen de casos de prueba y normas aplicadas.",
 ]),
]

C["Glosario de Términos y Acrónimos"] = [
 B([
   "**SGSI** — Sistema de Gestión de Seguridad de la Información.",
   "**GRC** — Governance, Risk & Compliance (gobernanza, riesgo y cumplimiento).",
   "**OIV** — Operador de Importancia Vital, categoría definida por la Ley N.º 21.663.",
   "**ANCI** — Agencia Nacional de Ciberseguridad (Chile).",
   "**RBAC** — Control de acceso basado en roles (Role-Based Access Control).",
   "**JWT** — JSON Web Token, mecanismo de autenticación por token.",
   "**Madurez del SGSI** — porcentaje de avance ponderado de los controles ISO/IEC 27001.",
   "**Ticket** — registro de denuncia o reporte de incidente recibido por el canal público.",
   "**Bandeja** — vista confidencial de tickets destinada al encargado de ciberseguridad.",
   "**Bitácora de auditoría** — registro encadenado por hash de los hitos de un ticket.",
 ]),
]

C["Lista de Abreviaturas"] = [
 T(["Abreviatura", "Significado"], [
   ["SGSI", "Sistema de Gestión de Seguridad de la Información"],
   ["ISO", "Organización Internacional de Normalización"],
   ["ANCI", "Agencia Nacional de Ciberseguridad"],
   ["OIV", "Operador de Importancia Vital"],
   ["GRC", "Governance, Risk & Compliance"],
   ["RBAC", "Role-Based Access Control"],
   ["JWT", "JSON Web Token"],
   ["API", "Application Programming Interface"],
   ["REST", "Representational State Transfer"],
   ["SPA", "Single Page Application"],
   ["KPI", "Key Performance Indicator"],
   ["SLA", "Service Level Agreement"],
   ["RPO", "Recovery Point Objective"],
   ["RTO", "Recovery Time Objective"],
   ["UAT", "User Acceptance Testing"],
   ["OWASP", "Open Worldwide Application Security Project"],
   ["BPMN", "Business Process Model and Notation"],
   ["UML", "Unified Modeling Language"],
   ["SMTP", "Simple Mail Transfer Protocol"],
   ["TLS", "Transport Layer Security"],
   ["LLM", "Large Language Model"],
   ["HMAC", "Hash-based Message Authentication Code"],
   ["CISO", "Chief Information Security Officer"],
 ]),
]

C["INTRODUCCIÓN"] = [
 P("El Hospital Félix Bulnes Cerda es un establecimiento público de alta complejidad que, en su condición de Operador de Importancia Vital, debe mantener un nivel de madurez verificable en la implementación de controles de seguridad de la información (ISO/IEC 27001) y reportar incidentes de ciberseguridad a la ANCI dentro de plazos legales. Actualmente, el seguimiento del estado de los controles y de su evidencia se realiza de manera manual y dispersa, sin una herramienta centralizada que permita visualizar la madurez alcanzada ni gestionar de forma estructurada el cumplimiento."),
 P("Este informe consolida la formulación del proyecto (Unidad 1) y su desarrollo e implementación (Unidad 2), y documenta la solución tecnológica construida: un sistema de tipo GRC que permite al encargado de ciberseguridad administrar controles, evidencias, incidentes, terceros y personas; visualizar gráficamente el avance del SGSI; administrar usuarios mediante roles y auditoría; y recibir denuncias y reportes anónimos a través de una ticketera confidencial. El documento presenta el problema y su justificación, el marco teórico y el estado del arte, los objetivos, el levantamiento de requerimientos, la solución propuesta, la metodología de trabajo, la arquitectura tecnológica, los indicadores y niveles de servicio, el plan de pruebas, la implementación y sus resultados, el análisis de factibilidad, los planes de operación y mantenimiento y las consideraciones de seguridad y cumplimiento, finalizando con las conclusiones y las referencias."),
 P("El alcance considera los siete módulos de negocio originales y dos incorporaciones formalizadas con el Product Owner: el módulo de Usuarios (21-10-2026) y la Ticketera, complementada el 15-12-2026 con un asistente de apoyo y una bitácora de auditoría. La solución respeta la arquitectura empresarial del hospital, no se integra en línea con el sistema clínico Trakcare y se despliega en la red interna, en consistencia con las restricciones propias de un operador de importancia vital."),
]

C["Descripción de la organización"] = [
 P("El Hospital Félix Bulnes Cerda es una **institución pública de salud**, establecimiento hospitalario de alta complejidad dependiente del Servicio de Salud Metropolitano Occidente (SSMOCC) y, en última instancia, del Ministerio de Salud de Chile. Es hospital de referencia para la comuna de Cerro Navia y sectores aledaños de la Región Metropolitana, con atención de urgencia adulto, infantil y obstétrica, hospitalización y atención ambulatoria."),
]

C["Antecedentes de la Organización."] = [
 B([
   "**Tipo y rubro:** institución pública de salud, establecimiento hospitalario de alta complejidad.",
   "**Posicionamiento:** hospital de referencia con atención de urgencia, hospitalización y atención ambulatoria.",
   "**Estructura:** organización jerárquico-funcional, con Dirección del establecimiento, subdirecciones y unidades de apoyo transversal, entre ellas la unidad o el encargado de ciberseguridad.",
   "**Estándares y normativa adoptada:** ISO/IEC 27001:2022 (en proceso de implementación), Ley N.º 21.663 (Marco de Ciberseguridad e Infraestructura Crítica), Leyes N.º 19.628 y 21.719 (protección de datos personales) y taxonomía de incidentes de la ANCI.",
   "**Arquitectura tecnológica:** sistema clínico centralizado Trakcare, con soporte de mesa de ayuda interna (08:00–17:00) y de proveedor InterSystems (17:00–06:59).",
 ]),
 P("Los marcadores institucionales pendientes (organigrama oficial, misión y visión, e indicador de gestión «15.4») deben validarse directamente con el mandante antes de la entrega formal, conforme a lo indicado en la formulación del proyecto."),
]

C["Diagnóstico de la situación actual"] = [
 P("El hospital dispone de un catálogo de controles de seguridad basado en las categorías organizacional, de personas, física y tecnológica del Anexo A de ISO/IEC 27001. El estado de avance de cada control (no iniciado, iniciado, implementado o gestionado) y su evidencia asociada se registran de forma manual y no estandarizada, mediante planillas, correos y actas. No existe un repositorio único que permita conocer, para cada grupo de control, cuántos controles existen, cuál es su estado y qué evidencia lo sustenta (registros de capacitación, actas firmadas, cláusulas contractuales, revisiones de antecedentes, entre otros)."),
 P("Esta situación dificulta la rendición de cuentas ante la Dirección y ante los organismos reguladores, y expone al hospital a incumplimientos de la Ley 21.663, en particular en la gestión de incidentes y en los plazos de reporte."),
]

C["Descripción del problema"] = [
 P("El problema central es la ausencia de una herramienta centralizada y auditable para gestionar el cumplimiento del SGSI. En concreto:"),
 B([
   "No es posible calcular ni comunicar de manera visual el **nivel de madurez** del SGSI por dominio ni de forma global.",
   "La gestión de **incidentes** no está integrada a una clasificación formal según la taxonomía ANCI, lo que genera incertidumbre sobre qué eventos deben reportarse y en qué plazo (alerta temprana de 3 h; reporte de 72 h o 15 días según severidad).",
   "El control de cláusulas de seguridad en **contratos, licitaciones y acuerdos con terceros** es incompleto y disperso, al igual que los controles del **ciclo de vida del personal**.",
   "No existe un **canal formal interno o público** para que funcionarios u otras personas presenten denuncias o reportes, incluso de forma anónima; el reporte depende del analista del CISO.",
   "La administración de **cuentas** se realiza por carga inicial (seed), sin interfaz para crear, modificar, habilitar o deshabilitar usuarios y roles, debilitando el control de acceso y la trazabilidad ante desvinculaciones.",
 ]),
]

C["Actualización del problema"] = [
 P("Respecto del diagnóstico inicial, el alcance se actualizó en dos hitos. El **21-10-2026**, en reunión con el Product Owner, se incorporaron dos brechas adicionales al problema y su solución: (a) la ausencia de un canal confidencial y anónimo para reportar denuncias e incidentes, y (b) la falta de una interfaz de administración de usuarios con baja lógica de personal desvinculado. Esto amplió la solución de siete a nueve módulos, de cuatro a cinco roles y de seis a once tablas."),
 P("El **15-12-2026** se incorporó como evolución menor del módulo Ticketera un asistente (chatbot) de apoyo para sugerir categoría y severidad percibida, y una bitácora de auditoría de tickets con hash encadenado que permite el seguimiento interno sin identificar al denunciante. El estado actual del proyecto refleja estos cambios implementados y documentados, manteniendo el hito ES2 del 11-12-2026."),
]

C["Justificación del problema"] = [
 P("La justificación se sustenta en la obligación legal del hospital como Operador de Importancia Vital y en la necesidad de fortalecer la gobernanza de la seguridad de la información, minimizando el riesgo operacional y reputacional."),
]

C["Relevancia del problema"] = [
 P("El hospital tiene obligaciones legales directas (Ley 21.663 como OIV y Ley de Protección de Datos Personales sobre fichas clínicas), cuyo cumplimiento se mide, entre otros, mediante un indicador de gestión institucional asociado al avance de implementación del SGSI (referido en la entrevista con el mandante como «compromiso/meta 15.4»). El incumplimiento expone al hospital a sanciones normativas y, más relevante aún, a riesgos sobre la continuidad de la atención de pacientes y la confidencialidad de su información clínica (se reportó un incidente real de ransomware con exfiltración de historial clínico completo, clasificado como severidad crítica)."),
]

C["Complejidad del problema"] = [
 P("La complejidad radica en la heterogeneidad de los controles a gestionar (organizacionales, de personas, físicos y tecnológicos), la multiplicidad de tipos de evidencia, la necesidad de trazabilidad temporal (plazos legales de reporte) y la participación de actores con responsabilidades distintas (encargado de ciberseguridad, administrador de contratos, referente técnico, director, administrador de sistema y denunciantes externos). Se requiere además proteger la confidencialidad de las denuncias y separar la administración técnica de usuarios de la gestión de los tickets."),
]

C["Revisión sistemática de literatura"] = [
 P("Se realizó una revisión de fuentes normativas y técnicas para sustentar la propuesta, priorizando normas oficiales, legislación chilena, guías de la industria y documentación de las tecnologías seleccionadas. Las fuentes principales son ISO/IEC 27001:2022 e ISO/IEC 27002:2022 (SGSI y controles), la Ley N.º 21.663 y la taxonomía ANCI (ciberseguridad), las Leyes N.º 19.628 y 21.719 (protección de datos), la Guía Scrum 2020 y PMBOK (gestión), OWASP (seguridad de aplicaciones) y la documentación oficial de FastAPI, React, PostgreSQL y SQLAlchemy. La selección se orientó a fuentes de los últimos cinco años y a estándares vigentes aplicables al sector salud."),
]

C["Marco teórico conceptual"] = [
 P("El marco teórico que sustenta la solución cubre los siguientes ejes:"),
 B([
   "**Sistemas de Gestión de Seguridad de la Información (SGSI)** e ISO/IEC 27001:2022 (ciclo PDCA, Anexo A y sus cuatro categorías de controles) e ISO/IEC 27002:2022 (guía de implementación).",
   "**Marco normativo chileno de ciberseguridad:** Ley N.º 21.663, rol de la ANCI, concepto de Operador de Importancia Vital y taxonomía de incidentes.",
   "**Protección de datos personales en salud:** Ley N.º 19.628 y su actualización por la Ley N.º 21.719, aplicadas a fichas clínicas electrónicas.",
   "**Modelos de madurez** de seguridad de la información como sustento metodológico para calcular y visualizar el porcentaje de avance de los controles.",
   "**Herramientas GRC** y buenas prácticas de dashboards de cumplimiento normativo en el sector salud.",
   "**Metodologías de desarrollo de software** (predictiva vs. ágil) aplicables a un sistema de gestión como el propuesto.",
 ]),
]

C["Tecnologías y soluciones existentes"] = [
 P("Mediante una comparación cualitativa y cuantitativa (escala 1–5 con criterios ponderados) se evaluaron las alternativas de cada capa tecnológica y de la metodología de desarrollo. Los resultados principales se resumen a continuación."),
 T(["Capa / decisión", "Alternativas comparadas", "Selección"], [
   ["Backend (API REST)", "FastAPI, Django, Flask, Node.js + Express", "FastAPI (4.30/5)"],
   ["Frontend (SPA)", "React + Vite, Angular, Vue 3", "React 18 + TypeScript + Vite (4.55/5)"],
   ["Base de datos", "PostgreSQL, MySQL/MariaDB, SQLite", "PostgreSQL (producción) / SQLite (desarrollo) (4.85/5)"],
   ["Metodología", "Scrum, Kanban, Cascada", "Scrum (4.70/5)"],
   ["Asistente (chatbot)", "Motor de reglas local, LLM en nube, LLM autoalojado, plataformas de chatbot", "Motor de reglas local + LLM opcional"],
 ]),
 P("En todos los casos la alternativa seleccionada obtuvo el mayor puntaje ponderado, considerando madurez, curva de aprendizaje del equipo, seguridad, costo (software 100 % libre), desempeño, integración y soporte. FastAPI se impuso por su tipado con Pydantic y documentación OpenAPI automática; React por su ecosistema de gráficos (Recharts); PostgreSQL por integridad referencial y auditoría; y Scrum por la validación incremental con el mandante."),
]

C["Objetivo General"] = [
 P("Desarrollar un Sistema de Gestión de Seguridad de la Información (SGSI) que permita al Hospital Félix Bulnes Cerda registrar, medir y visualizar el nivel de madurez de sus controles ISO/IEC 27001, gestionar incidentes de ciberseguridad conforme a la Ley 21.663, administrar usuarios con roles y auditoría, y recibir denuncias y reportes anónimos mediante una ticketera confidencial, con el fin de fortalecer su capacidad de cumplimiento normativo y de toma de decisiones en seguridad de la información."),
]

C["Objetivos Específicos"] = [
 N([
   "Diseñar el modelo de datos del SGSI (once tablas), preservando el anonimato y la trazabilidad de la información.",
   "Implementar los módulos de controles, evidencias, cálculo de madurez, incidentes, terceros, personas y reportería para apoyar el cumplimiento de ISO/IEC 27001 y de la Ley 21.663.",
   "Implementar la administración de usuarios con RBAC de cinco roles, acceso exclusivo de admin_sistema, baja lógica y auditoría de operaciones sensibles.",
   "Implementar la ticketera con formulario público anónimo, bandeja confidencial, notificaciones seleccionables, consulta segura de estado y conversión a incidente formal.",
   "Definir controles de seguridad y disponibilidad para proteger el anonimato, la confidencialidad y la trazabilidad, reduciendo el abuso del endpoint público.",
   "Validar los módulos y sus permisos mediante pruebas funcionales (50 casos) con datos de prueba y participación del encargado de ciberseguridad.",
 ]),
]

C["Técnicas utilizadas"] = [
 P("Para el levantamiento de requerimientos se utilizó una **entrevista semiestructurada** al encargado de ciberseguridad del hospital (Miguel Godoy), enfocada en el estado actual de la gestión del SGSI, incidentes y controles de terceros y personas. Como instrumento complementario se registraron las minutas de las reuniones de cambio de alcance del 21-10-2026 y del 15-12-2026 con el Product Owner. La documentación de requerimientos sigue historias de usuario (método adaptativo), compatibles con el estándar IEEE 830."),
]

C["Requerimientos funcionales"] = [
 P("Los requerimientos funcionales se expresan como historias de usuario, entre las que destacan:"),
 B([
   "Registrar cada control ISO/IEC 27001 con su dominio, estado y evidencia, y visualizar la madurez por dominio y global en gráficos.",
   "Registrar incidentes según la taxonomía ANCI y recibir alertas de vencimiento de plazos (3 h / 72 h / 15 días).",
   "Registrar cláusulas de seguridad de proveedores y controles del ciclo de vida de las personas.",
   "Administrar usuarios (alta, edición, rol, restablecimiento de contraseña y baja lógica con auditoría), en exclusiva para admin_sistema.",
   "Crear desde el formulario público, sin autenticación, un ticket de tipo denuncia o reporte_incidente con categoría, descripción, área, fecha, severidad percibida y adjuntos opcionales, con notificación por correo y/o bandeja.",
   "Gestionar la bandeja confidencial, cambiar estados, convertir el ticket en incidente formal y consultar el estado por código de seguimiento.",
   "Apoyar al denunciante con un asistente (chatbot) que sugiere categoría y severidad, y auditar cada hito del ticket sin identificar al denunciante.",
 ]),
]

C["Requerimientos no funcionales"] = [
 B([
   "**Anonimato:** los tickets no almacenan nombre, correo, IP, user-agent, token de sesión ni FK al usuario que reporta.",
   "**Confidencialidad:** el contenido y los adjuntos de tickets solo son accesibles al encargado de ciberseguridad.",
   "**Control de acceso y auditoría:** RBAC de cinco roles, con trazabilidad de quién, qué y cuándo en altas, cambios, restablecimientos y estados.",
   "**Disponibilidad y protección frente a abuso:** canal público HTTPS en la red interna, con limitación de solicitudes, validación estricta y manejo de errores sin detalles internos.",
   "**Seguridad de la información:** cifrado en tránsito (TLS), cifrado/permisos en reposo, hash PBKDF2 de contraseñas e integridad de la bitácora con HMAC.",
   "**Rendimiento:** p95 ≤ 500 ms en operaciones CRUD, ≥ 10 usuarios concurrentes y dashboard con carga ≤ 3 s.",
   "**Compatibilidad:** despliegue compatible con la infraestructura existente del hospital, sin integración en línea con Trakcare.",
 ]),
]

C["Matriz de Trazabilidad de Requerimientos"] = [
 P("La matriz vincula los requerimientos con los objetivos del proyecto y con las pruebas que verifican su cumplimiento."),
 T(["Requerimiento (historia de usuario)", "Objetivo(s)", "Casos de prueba"], [
   ["Autenticación y roles RBAC", "OE-3, OE-6", "CP-01, CP-02, CP-03, CP-07, CP-14"],
   ["Registrar controles y evidencias", "OE-2", "CP-04, CP-05, CP-06"],
   ["Visualizar madurez", "OE-2", "CP-08, CP-09"],
   ["Gestionar incidentes con plazos", "OE-2", "CP-10, CP-11, CP-12"],
   ["Gestionar terceros y personas", "OE-2", "CP-13, CP-14, CP-15"],
   ["Exportar reportes", "OE-2", "CP-16"],
   ["Gestionar usuarios y auditoría", "OE-3, OE-5", "CP-20 a CP-26"],
   ["Crear, notificar y gestionar tickets confidenciales", "OE-4, OE-5", "CP-27 a CP-36"],
   ["Asistente (chatbot) del formulario", "OE-4, OE-5", "CP-39 a CP-44"],
   ["Auditoría y seguimiento sin identidad", "OE-4, OE-5", "CP-45 a CP-50"],
   ["Protección del canal público", "OE-5", "CP-29, CP-36 a CP-38, CP-43, CP-44, CP-47"],
   ["Rendimiento y seguridad", "OE-5, OE-6", "CP-17, CP-18, CP-19, CP-25, CP-33, CP-36, CP-37"],
 ]),
]

C["Formulación de la solución"] = [
 P("Se propone una aplicación web de tipo GRC que centraliza **nueve módulos**:"),
 B([
   "**Controles ISO/IEC 27001** — catálogo por dominio, estado y evidencia.",
   "**Evidencias** — carga y trazabilidad documental asociada a controles.",
   "**Madurez** — indicadores por dominio y consolidado con visualización gráfica.",
   "**Incidentes** — clasificación ANCI, plazos legales y alertas de vencimiento.",
   "**Terceros** — verificación de cláusulas de seguridad en contratos.",
   "**Personas** — controles del ciclo de vida del personal.",
   "**Reportería** — informes exportables para gestión y auditoría.",
   "**Usuarios** — CRUD con RBAC, baja lógica y auditoría (exclusivo de admin_sistema).",
   "**Ticketera** — formulario público anónimo, bandeja confidencial, notificaciones y conversión a incidente.",
 ]),
 P("La solución reemplaza el trabajo manual disperso por un sistema único, auditable y con visualización orientada a la toma de decisiones de la Dirección del hospital."),
]

C["Alcance y restricciones"] = [
 P("**Dentro del alcance:** los nueve módulos; administración de usuarios solo por admin_sistema (sin borrado físico, con prevención de deshabilitar al último administrador activo); formulario público /reportar sin autenticación en la red interna; bandeja y ciclo de vida de tickets exclusivo del encargado; RBAC de cinco roles; y medidas de seguridad para la ticketera (HTTPS, limitación de solicitudes, validación de adjuntos y almacenamiento confidencial)."),
 P("**Fuera del alcance:** integración automática con Trakcare; reporte automatizado directo a la plataforma de la ANCI; y certificación formal ISO 27001 del hospital."),
 P("**Restricciones:** tiempo del semestre académico, disponibilidad del mandante y ausencia de acceso a datos reales de pacientes (se utilizan datos ficticios/anonimizados para pruebas)."),
]

C["Impacto esperado"] = [
 P("El impacto esperado es organizacional y de gestión: un repositorio único y auditable del SGSI, visibilidad del nivel de madurez para la Dirección, cumplimiento de los plazos legales de reporte, un canal formal y confidencial para denuncias y reportes, y una administración de accesos trazable que reduce el riesgo de cuentas de personas desvinculadas. Los indicadores (KPI) permiten medir el avance en cada uno de estos ámbitos."),
]

C["Procesos de negocio afectados"] = [
 P("**AS-IS:** la gestión de seguridad de la información se realiza con planillas, correos y actas, sin trazabilidad central ni canal de reporte; la administración de cuentas depende de cargas iniciales manuales."),
 P("**TO-BE:** el proceso de gestión de seguridad y cumplimiento normativo queda soportado por el SGSI, con participación del encargado de ciberseguridad, del administrador de sistema y de los funcionarios/denunciantes mediante el formulario público; interactúa con TI (soporte), abastecimiento (contratos) y recursos humanos (controles de personas)."),
]

C["Registro de interesados"] = [
 P("La siguiente tabla resume los interesados y su rol; la matriz RACI por actividad se mantiene en los anexos de planificación."),
 T(["Interesado", "Rol", "Interés / impacto"], [
   ["Encargado de Ciberseguridad (Miguel Godoy)", "Mandante / usuario principal", "Gestionar incidentes, bandeja y tickets; supervisar el SGSI"],
   ["Funcionarios y denunciantes", "Usuarios internos o actores anónimos", "Reportar denuncias e incidentes sin revelar identidad"],
   ["Administrador de Sistema (admin_sistema)", "Administrador técnico", "Gestionar cuentas y roles con trazabilidad; sin acceso al contenido de tickets"],
   ["Dirección del Hospital", "Patrocinador", "Visibilidad de cumplimiento y riesgo"],
   ["Equipo de Informática", "Soporte técnico", "Mantención de plataforma, HTTPS, almacenamiento y correo"],
   ["Administrador de Contratos", "Usuario secundario", "Registro de cláusulas de seguridad"],
   ["Proveedor Trakcare (InterSystems)", "Tercero", "Referencia de soporte, no usuario directo"],
   ["ANCI", "Ente regulador", "Receptor final de reportes formales de incidentes"],
 ]),
]

C["Indicadores de gestión"] = [
 P("El sistema define 12 KPI con detalle SMART; el resumen se presenta a continuación y el detalle completo en la sección de KPI y SLA."),
 T(["Código", "Indicador", "Meta"], [
   ["KPI-01", "% de madurez global del SGSI", "≥ 60 % al cierre"],
   ["KPI-02", "% de controles con evidencia registrada", "≥ 80 %"],
   ["KPI-03", "% de incidentes reportados dentro de plazo legal", "100 %"],
   ["KPI-04", "% de terceros con cláusulas de seguridad cumplidas", "≥ 90 %"],
   ["KPI-05", "% de controles de personas en estado gestionado", "≥ 75 %"],
   ["KPI-06", "Disponibilidad del sistema (uptime)", "≥ 99 %"],
   ["KPI-07", "Tiempo medio de registro de incidente", "≤ 30 min"],
   ["KPI-08", "Adopción (sesiones/semana)", "≥ 20"],
   ["KPI-09", "Tiempo medio de primera respuesta a tickets", "≤ 24 h hábiles"],
   ["KPI-10", "% de tickets gestionados dentro de SLA", "≥ 90 %"],
   ["KPI-11", "Deshabilitación oportuna de cuentas desvinculadas", "100 % (≤ 1 día hábil)"],
   ["KPI-12", "Concordancia de la sugerencia del chatbot", "≥ 70 %"],
 ]),
]

C["Niveles de servicio"] = [
 P("Los acuerdos de nivel de servicio son referenciales y deben validarse con el mandante. Los principales compromisos son:"),
 T(["Parámetro", "Compromiso"], [
   ["Horario de servicio", "Lunes a viernes, 08:00–17:00"],
   ["Disponibilidad", "≥ 99 % mensual en horario de servicio"],
   ["Tiempo de respuesta/resolución", "Crítica 30 min/4 h · Alta 1 h/8 h · Media 4 h/24 h · Baja 8 h/5 días hábiles"],
   ["RPO", "≤ 24 h (BD, evidencias y adjuntos)"],
   ["RTO", "≤ 8 h hábiles"],
   ["Respaldo", "Diario incremental + semanal completo; retención ≥ 30 días"],
   ["Rendimiento API", "p95 ≤ 500 ms en operaciones CRUD"],
 ]),
]

C["Metodología de desarrollo"] = [
 P("Se adoptó una metodología **ágil (Scrum)**, dada la necesidad de validar de forma incremental los nueve módulos directamente con el mandante, priorizando la retroalimentación y refinando los requerimientos en el backlog. Se descartó Cascada por la evolución del alcance y Kanban como marco único por su menor estructura de hitos, aunque sus tableros se usan como apoyo dentro del sprint."),
]

C["Duración y cronograma"] = [
 P("La duración total fue de **11 semanas**, alineada con los hitos EF2 y ES2 (11-12-2026). El cronograma se organiza en siete fases: formulación y requisitos, diseño, sprint Usuarios, sprint Ticketera, pruebas, documentación y cierre. El cambio de alcance del 21-10-2026 se absorbió mediante dos sprints adicionales (Usuarios y Ticketera) y solapamiento controlado entre pruebas, documentación y cierre, protegiendo la fecha ES2. El detalle de fases y la carta Gantt se presentan en los anexos."),
]

C["Equipo de trabajo"] = [
 P("El equipo está compuesto por tres integrantes (Priscila Bahamóndez como líder y dos integrantes), con el acompañamiento del académico guía (Luis Bravo) y la contraparte del mandante (Miguel Godoy, encargado de ciberseguridad). Los roles del proyecto se distribuyen según la matriz RACI de la formulación y los roles del sistema se definen mediante RBAC de cinco perfiles."),
]

C["Plan de recursos"] = [
 P("**Humanos:** tres estudiantes, académico guía y mandante. **Tecnológicos:** entorno de desarrollo local (Python venv, Node.js/npm, VS Code, Git/GitHub, Docker opcional) y servidores referenciales de producción (APP-01, DB-01, NAS-01, BK-01). **Licencias:** software 100 % libre/open source, con costo de licencias $0. El relay SMTP institucional es un servicio existente del hospital."),
]

C["Gestión de Riesgos"] = [
 P("Los riesgos principales y sus medidas se resumen en la siguiente matriz."),
 T(["Riesgo", "Probabilidad", "Impacto", "Medida principal"], [
   ["Falla de servidor de aplicaciones", "Media", "Alto", "Documentación de reinstalación y respaldo de configuración"],
   ["Pérdida/corrupción de base de datos", "Baja", "Crítico", "Respaldo diario (RPO ≤ 24 h)"],
   ["Ataque/ransomware", "Media", "Crítico", "Segmentación, respaldos offline, antivirus"],
   ["Abuso o spam del formulario público", "Media", "Alto", "Rate limiting, validación y sanitización"],
   ["Caída del relay SMTP", "Media", "Medio", "Bandeja interna y reintentos; el ticket no se bloquea"],
   ["Falla del chatbot/LLM", "Media", "Bajo", "Formulario manual; fallback al motor local"],
   ["Fuga de contenido de denuncias", "Baja", "Crítico", "Acceso exclusivo del encargado y mínimo privilegio"],
   ["Error humano (cambio mal aplicado)", "Media", "Medio", "Gestión de cambios controlada"],
 ]),
]

C["Gestión del Cronograma"] = [
 P("El cronograma se revisa al cierre de cada sprint, re-priorizando el backlog. El cambio de alcance del 21-10-2026 se gestionó como cambio **Mayor** con aprobación del Product Owner; el cambio del 15-12-2026 (chatbot y auditoría) como evolución **menor** de la Ticketera, sin alterar la línea base. Se mantiene la fecha ES2 del 11-12-2026 mediante solapamiento controlado y holgura."),
]

C["Reconocimiento de arquitectura empresarial"] = [
 P("El Hospital Félix Bulnes Cerda es una organización pública de salud con estructura jerárquico-funcional. Para ordenar el análisis se utiliza una vista de arquitectura empresarial en cuatro capas (inspirada en TOGAF):"),
 T(["Capa", "Elemento institucional", "Elemento del proyecto"], [
   ["Negocio", "Gestión de seguridad de la información y cumplimiento normativo (Ley 21.663)", "Objetivo general y objetivos específicos del SGSI"],
   ["Aplicación", "Funciones del encargado de ciberseguridad, administrador de contratos, referente técnico, director y administrador técnico", "Nueve módulos y RBAC de cinco roles"],
   ["Datos", "Evidencia documental, registros de usuarios y tickets anónimos", "Once tablas; tickets sin vínculo con la identidad del emisor"],
   ["Tecnología", "Red corporativa y sistema Trakcare", "Aplicación web de tres capas; APP-01, DB-01, NAS-01, BK-01 y relay SMTP"],
 ]),
 P("La solución es compatible con la arquitectura existente: no modifica procesos asistenciales ni el sistema clínico Trakcare, respeta los roles de negocio del hospital, incorpora a los denunciantes mediante un formulario sin autenticación y mantiene la separación de funciones entre administración técnica y gestión de tickets."),
]

C["Análisis cualitativo y cuantitativo de tecnologías"] = [
 P("El análisis comparativo (escala 1–5 con criterios ponderados C1–C7) arrojó los siguientes puntajes ponderados:"),
 T(["Alternativa", "Backend", "Frontend", "Base de datos", "Metodología"], [
   ["Opción A", "FastAPI 4.30", "React + Vite 4.55", "PostgreSQL 4.85", "Scrum 4.70"],
   ["Opción B", "Django 4.15", "Vue 3 4.45", "MySQL 4.35", "Cascada 3.85"],
   ["Opción C", "Node/Express 3.95", "Angular 3.85", "SQLite 3.85", "Kanban 3.55"],
   ["Opción D", "Flask 3.85", "—", "—", "—"],
 ]),
 P("La selección final es: Python 3 + FastAPI + SQLAlchemy (backend), JWT + RBAC de cinco roles (autenticación), React 18 + TypeScript + Vite + Recharts (frontend), PostgreSQL en producción / SQLite en desarrollo (datos) y Scrum (metodología)."),
]

C["Tecnologías, herramientas, lenguajes y componentes seleccionados"] = [
 P("**Lenguajes:** Python 3.14 (backend), TypeScript 5.7 (frontend), HTML5/CSS3, SQL y JSON."),
 P("**Backend:** FastAPI, Uvicorn, SQLAlchemy, Pydantic, PyJWT, passlib/PBKDF2, python-multipart, smtplib/aiosmtplib, slowapi (opcional) y psycopg (PostgreSQL)."),
 P("**Frontend:** React 18.3, react-router-dom, Recharts, Vite 6.2 y TypeScript 5.7."),
 P("**Herramientas:** VS Code, Git/GitHub, venv/pip, Node.js/npm, Swagger UI, DBeaver, Docker (opcional), Draw.io, PlantUML y Mermaid."),
 P("**Hardware de producción (referencial):** APP-01 (2 vCPU, 4 GB RAM, 40 GB SSD), DB-01 (2 vCPU, 4 GB RAM, 100 GB SSD RAID1), NAS-01 (100+ GB) y BK-01 (respaldo)."),
 P("**Servicios TI:** hosting/despliegue, DNS, certificado TLS, respaldo, monitoreo, mesa de ayuda, gestión de usuarios/cambios y relay SMTP institucional (requerido para correo)."),
]

C["Diagramas de Arquitectura"] = [
 P("A continuación se describen los diagramas que documentan la solución, en notación BPMN, UML, modelo de datos, topología, infraestructura y arquitectura general. Los diagramas editables se encuentran en formato .drawio y sus exportaciones en los anexos del proyecto."),
]

C["Diagrama BPMN"] = [
 P("Se modelaron **cinco procesos principales** con sus subprocesos, actores (pools/carriles), eventos, tareas, compuertas y flujos:"),
 B([
   "**P1 — Gestión de controles ISO/IEC 27001:** registrar control, gestionar evidencia, actualizar estado, validar/aprobar y publicar madurez.",
   "**P2 — Gestión de incidentes:** clasificar (taxonomía ANCI), computar plazos, alertar, reportar a la ANCI, contener y cerrar; admite origen por evento detectado o por ticket derivado.",
   "**P3 — Gestión de terceros/proveedores:** registrar contrato, revisar checklist, verificar cumplimiento, corregir y publicar estado.",
   "**P4 — Gestión de usuarios:** listar/consultar, crear/editar, restablecer contraseña, habilitar/deshabilitar y auditar.",
   "**P5 — Gestión de tickets:** completar formulario, validar adjuntos, anonimizar/registrar, notificar, analizar, derivar a incidente, consultar estado, asistir con chatbot y auditar.",
 ]),
]

C["Diagrama de Casos de Uso"] = [
 P("El diagrama de casos de uso considera **seis actores** (cinco roles autenticados —encargado, admin_contratos, referente_tecnico, director y admin_sistema— y el actor externo no autenticado funcionario/denunciante) y **17 casos de uso (UC-01 a UC-17)**. Entre los principales: UC-01 iniciar sesión; UC-02 a UC-08 gestionar controles, evidencias, madurez, incidentes, terceros, personas y reportes; UC-09/UC-10 gestionar usuarios y sus roles/estado; UC-11 crear ticket público; UC-12 gestionar la bandeja; UC-13 convertir ticket en incidente; UC-14 consultar estado por código; UC-15 notificar al equipo; UC-16 asistir con chatbot; y UC-17 auditar el ticket."),
 P("La gestión de usuarios queda reservada a admin_sistema y la bandeja de tickets al encargado; el formulario público es la única excepción expresa a la autenticación y no habilita acceso anónimo al resto del sistema."),
]

C["Diagrama de Componentes"] = [
 P("La solución sigue una arquitectura monolítica modular en tres capas. En el frontend, una SPA React + TypeScript con páginas por módulo, componentes reutilizables y un cliente HTTP que adjunta JWT en rutas privadas (el formulario público no usa token). En el backend, una API FastAPI con routers de negocio, usuarios, tickets y public_tickets, más los módulos asistente.py (chatbot) y auditoria_tickets.py (bitácora con hash encadenado), seguridad JWT/PBKDF2 + RBAC, servicios de plazos y madurez, y el ORM SQLAlchemy. En la capa de datos, la base relacional (PostgreSQL/SQLite) y el almacenamiento restringido de evidencias y adjuntos; como sistemas externos, el relay SMTP institucional y un proveedor LLM opcional."),
]

C["Modelo de Datos"] = [
 P("El modelo relacional está compuesto por **once tablas**: usuarios, controles, evidencias, incidentes, terceros, persona_controles, tickets, ticket_adjuntos, notificaciones, ticket_auditoria y auditoria_usuarios. Las relaciones principales son: controles 1:N evidencias; tickets 1:N adjuntos, notificaciones y ticket_auditoria; tickets 0..1 incidente (relación opcional 1:1 al derivar); y usuarios como actor y objetivo de auditoria_usuarios."),
 P("**Decisión de anonimato por diseño:** la tabla tickets no tiene FK a usuarios ni almacena nombre, correo, IP, user-agent o token del emisor, de modo que una denuncia no puede vincularse a una cuenta. La bitácora ticket_auditoria referencia únicamente al funcionario del equipo que actúa, nunca al denunciante. Los catálogos (roles, dominios, estados, tipos y categorías) se documentan en el diccionario de datos de los anexos."),
]

C["Topología de Comunicaciones"] = [
 P("La solución se despliega en **tres zonas de seguridad** separadas por firewalls: zona de usuarios (LAN hospitalaria), zona DMZ (servidor web/aplicación) y zona de datos aislada (PostgreSQL, NAS y respaldo). El formulario público /reportar permanece restringido a la LAN; la única salida de la aplicación es TCP 587 (STARTTLS) hacia el relay SMTP institucional y, opcionalmente, HTTPS hacia el proveedor LLM si se habilita. No existen flujos con la red clínica (Trakcare) ni integración en línea con la ANCI."),
]

C["Diagrama de Infraestructura Física/Lógica"] = [
 P("La infraestructura se organiza en la sala de servidores (FW-01/FW-02, APP-01, DB-01, NAS-01, BK-01 y SMTP-01 institucional) y la zona de usuarios (switch SW-01 y estaciones de trabajo con navegador). El patrón de despliegue es cliente-servidor en tres capas; APP-01 ejecuta Nginx (proxy inverso y rate limiting) + Uvicorn/FastAPI, DB-01 aloja PostgreSQL y NAS-01 separa las carpetas evidencias/ y evidencias/tickets/ con permisos restringidos."),
]

C["Diagrama de Arquitectura General"] = [
 P("El diagrama general integra software y hardware: la capa de presentación (SPA en navegador), la capa de aplicación (Nginx + FastAPI con los nueve módulos y los servicios de seguridad, notificaciones, asistente y auditoría) y la capa de datos (PostgreSQL y sistema de archivos), más los servicios transversales de seguridad, monitoreo y respaldo. Las decisiones de arquitectura (ADR-05 a ADR-09) documentan el anonimato sin FK, el endpoint público acotado y protegido, la notificación tolerante a fallos, el chatbot local por defecto y la auditoría con hash encadenado."),
]

C["Descripción detallada de KPI"] = [
 P("Los 12 KPI se definen con detalle SMART y se calculan desde las fuentes de datos del propio sistema. La siguiente tabla resume la fórmula, la meta y la fuente de cada uno."),
 T(["KPI", "Fórmula / medición", "Meta", "Fuente"], [
   ["KPI-01", "Σ(peso estado de cada control) / total × 100", "≥ 60 %", "Módulo Madurez"],
   ["KPI-02", "(controles con ≥ 1 evidencia / total) × 100", "≥ 80 %", "Controles/Evidencias"],
   ["KPI-03", "(incidentes reportados a tiempo / reportables) × 100", "100 %", "Incidentes"],
   ["KPI-04", "(terceros en «cumple» / total) × 100", "≥ 90 %", "Terceros"],
   ["KPI-05", "(controles de personas «gestionado» / total) × 100", "≥ 75 %", "Personas"],
   ["KPI-06", "(horas disponibles / horas totales) × 100", "≥ 99 %", "Monitoreo /api/health"],
   ["KPI-07", "Σ(fecha_registro − fecha_deteccion) / n", "≤ 30 min", "Incidentes"],
   ["KPI-08", "Conteo de logins por semana", "≥ 20", "Autenticación"],
   ["KPI-09", "Σ(primera respuesta − creado_en) / n tickets", "≤ 24 h hábiles", "tickets"],
   ["KPI-10", "(tickets gestionados en SLA / total del período) × 100", "≥ 90 %", "tickets"],
   ["KPI-11", "(desvinculados deshabilitados a tiempo / informados) × 100", "100 %", "auditoria_usuarios"],
   ["KPI-12", "(sugerencias del chatbot coincidentes / revisadas) × 100", "≥ 70 %", "ticket_auditoria"],
 ]),
]

C["Descripción detallada de SLA"] = [
 P("Los SLA cubren disponibilidad, tiempos de respuesta y resolución por severidad, respaldo (RPO/RTO), rendimiento, seguridad y escalamiento. Los tiempos de respuesta/resolución por severidad son: crítica 30 min/4 h, alta 1 h/8 h, media 4 h/24 h y baja 8 h/5 días hábiles. Para la ticketera, el acuse y primera revisión es ≤ 24 h hábiles y la atención de tickets de severidad alta/crítica es ≤ 4 h hábiles; la baja de usuarios desvinculados es ≤ 1 día hábil. Los umbrales son referenciales y deben confirmarse con el mandante."),
]

C["Mecanismos de monitoreo"] = [
 P("El monitoreo se apoya en la verificación automática del endpoint **GET /api/health** (FastAPI) y en la supervisión de los servicios Nginx, Uvicorn y PostgreSQL, además del estado del relay SMTP y de las rutas públicas. Los logs de aplicación y del reverse proxy de la ruta pública se configuran para no registrar la IP del emisor. La medición de disponibilidad alimenta el KPI-06 y se reporta mensualmente en el módulo de Reportería."),
]

C["Estrategia de pruebas"] = [
 P("El plan de pruebas cubre la validación funcional y no funcional del SGSI sobre datos ficticios y anonimizados, con un enfoque por niveles:"),
 B([
   "**Unitarias:** reglas de madurez y plazos legales (Pytest).",
   "**Integración:** API ↔ ORM ↔ BD y flujo JWT/RBAC.",
   "**Sistema:** flujos completos de cada módulo.",
   "**Aceptación (UAT):** validación con el encargado de ciberseguridad.",
   "**Seguridad:** autenticación, RBAC, anonimato, rate limiting y adjuntos.",
   "**Rendimiento:** tiempos de respuesta y carga concurrente.",
 ]),
]

C["Casos de prueba"] = [
 P("El plan define **50 casos de prueba (CP-01 a CP-50)**, agrupados por módulo: autenticación (CP-01 a CP-03), controles/evidencias (CP-04 a CP-07), madurez (CP-08 a CP-09), incidentes (CP-10 a CP-12), terceros/personas/reportes (CP-13 a CP-16), no funcionales (CP-17 a CP-19), usuarios (CP-20 a CP-26), ticketera (CP-27 a CP-38), chatbot (CP-39 a CP-44) y auditoría (CP-45 a CP-50). Cada caso especifica pasos y resultado esperado; los casos críticos verifican anonimato, confidencialidad, RBAC, rate limiting y validación de adjuntos."),
]

C["Normas y estándares aplicados"] = [
 P("El desarrollo incorpora las siguientes normas y estándares, con justificación por componente:"),
 T(["#", "Norma / estándar", "Uso"], [
   ["N1/N2", "ISO/IEC 27001:2022 / 27002:2022", "Catálogo de controles y cálculo de madurez"],
   ["N3", "Ley N.º 21.663", "Taxonomía ANCI y plazos legales de reporte"],
   ["N4", "Ley N.º 19.628 / 21.719", "Protección y minimización de datos personales"],
   ["N5", "ISO/IEC 25010", "Calidad del software"],
   ["N6", "IEEE 830", "Especificación de requerimientos"],
   ["N7", "OWASP Top 10 / ASVS / API Security", "Seguridad de aplicaciones y API"],
   ["N8", "ISO/IEC 20000 / ITIL", "Gestión de servicios TI"],
   ["N9", "PMBOK (PMI)", "Gestión del proyecto"],
   ["N10", "OpenAPI / Swagger", "Documentación de la API"],
   ["N11", "ISO/IEC 27001 A.6.8 y 5.24–5.28", "Eventos e incidentes de seguridad"],
   ["N12", "ISO/IEC 27001 A.5.15–5.18 y 8.2", "Accesos e identidades privilegiadas"],
   ["N13", "ISO/IEC 27001 A.8.15 y 6.5", "Registro y responsabilidades al término"],
   ["N14", "OWASP ASVS / API Security", "Validación, control de acceso y rate limiting"],
   ["N15", "Ley N.º 21.719 / 19.628", "No recolectar identidad del reportante"],
 ]),
]

C["Herramientas de pruebas"] = [
 B([
   "**Swagger UI (/docs)** para pruebas manuales de la API.",
   "**Pytest** para pruebas unitarias e integración del backend (test_tickets.py y test_asistente_auditoria.py).",
   "**Vitest / Testing Library** para pruebas de componentes frontend.",
   "**Postman/cURL** para pruebas exploratorias de endpoints y **navegador** para validación manual de la SPA.",
 ]),
]

C["Implementación de la solución"] = [
 P("La solución se implementó en el backend FastAPI (routers auth, controles, evidencias, incidentes, madurez, terceros, personas, reportes, usuarios, tickets y public_tickets) y en el frontend React (páginas de login, dashboard, controles, incidentes, terceros, personas, reportes, usuarios, tickets y el formulario público /reportar). Se incorporó además la importación masiva de incidentes por CSV en el módulo Incidentes, el módulo asistente.py (chatbot de categoría y severidad) y el módulo auditoria_tickets.py (bitácora con HMAC encadenado), junto con el rediseño visual con la identidad del hospital."),
]

C["Resultados obtenidos"] = [
 P("Los resultados validan la funcionalidad comprometida: nueve módulos operativos, cinco roles con permisos separados, cálculo de madurez y plazos legales automáticos, formulario público anónimo con notificaciones por correo y/o bandeja, conversión de tickets a incidentes, administración de usuarios con baja lógica y auditoría, y bitácora de tickets con verificación de integridad. Las métricas se miden contra los KPI definidos; los valores reales de operación se registrarán una vez desplegado en producción."),
]

C["Validación con usuarios"] = [
 P("La validación funcional se realiza mediante pruebas UAT con el encargado de ciberseguridad sobre los flujos de negocio clave, complementada con los casos de prueba CP-01 a CP-16 y CP-20 a CP-50. Los resultados de la validación y las observaciones del mandante se registran como criterio de salida de la fase de pruebas."),
]

C["Comparación pre y post implementación"] = [
 T(["Aspecto", "Antes (AS-IS)", "Después (TO-BE)"], [
   ["Gestión de controles", "Planillas, correos y actas dispersas", "Catálogo único con estado y evidencia"],
   ["Madurez del SGSI", "Sin cálculo ni visualización", "Dashboard con % por dominio y global"],
   ["Incidentes", "Sin clasificación formal de plazos", "Taxonomía ANCI y plazos automáticos"],
   ["Reportes/denuncias", "Dependen del analista del CISO", "Formulario público anónimo con bandeja"],
   ["Administración de cuentas", "Carga inicial (seed) sin interfaz", "CRUD con RBAC, baja lógica y auditoría"],
   ["Trazabilidad", "Manual y no estandarizada", "Auditoría de usuarios y bitácora de tickets"],
 ]),
]

C["Repositorio oficial"] = [
 P("El código fuente se mantiene bajo control de versiones en el repositorio del proyecto (Git/GitHub), con el backend en la carpeta sgsi/backend y el frontend en sgsi/frontend. El enlace permanente se incorpora en los anexos junto con los extractos clave del código."),
]

C["Factibilidad técnica"] = [
 P("La solución es técnicamente viable: el stack seleccionado (Python/FastAPI, React/TypeScript, PostgreSQL/SQLite) está dentro de las competencias del equipo, no requiere integración en línea con Trakcare y se despliega en la infraestructura existente del hospital. El formulario público se sirve por HTTPS desde la red interna y aplica controles de anonimato y límites de solicitudes."),
]

C["Factibilidad operativa"] = [
 P("La factibilidad operativa se sustenta en la alineación de la solución con los roles existentes del hospital y en la adopción gradual: capacitación a los cinco roles, difusión del formulario público y del asistente, y soporte mediante la mesa de ayuda interna. La arquitectura en tres capas y la documentación de operación facilitan la implementación y la adopción por parte de informática."),
]

C["Factibilidad económica"] = [
 P("El proyecto es económicamente viable con **costo marginal cercano a $0**: software 100 % libre/open source (sin licencias), reutilización de infraestructura del hospital y equipo académico sin contratación externa. El único servicio adicional es el relay SMTP institucional ya existente, cuya habilitación gestiona TI."),
]

C["Factibilidad legal y regulatoria"] = [
 P("La solución es compatible con la Ley N.º 21.663 (deberes del OIV), las Leyes N.º 19.628 y 21.719 (protección y minimización de datos personales) y la normativa de seguridad aplicable. La ticketera es un canal de reporte de ciberseguridad y no sustituye los canales formales de denuncia laboral; su alcance y textos informativos deben validarse con el área jurídica del hospital antes de producción."),
]

C["Factibilidad ética"] = [
 P("El diseño incorpora consideraciones éticas: anonimato y minimización de datos del denunciante, privacidad por diseño, confidencialidad del contenido de los tickets y separación de funciones. El asistente de apoyo es orientativo y no reemplaza la decisión humana; su motor local evita el envío de relatos a terceros, y el proveedor LLM opcional enmascara datos personales y requiere aprobación de TI y jurídica."),
]

C["Plan de despliegue"] = [
 P("El despliegue se realiza por fases con ambientes progresivos (desarrollo → staging → producción), con criterios de paso definidos:"),
 T(["Fase", "Ambiente", "Actividades / criterio de paso"], [
   ["1. Desarrollo", "Local (SQLite)", "Construcción de módulos; typecheck y pruebas unitarias verdes"],
   ["2. Integración", "Staging (PostgreSQL)", "Migración, integración de Usuarios/Ticketera y UAT con SMTP simulado"],
   ["3. Producción", "Producción", "Instalación APP-01/DB-01/NAS-01, relay SMTP, usuario admin_sistema inicial, capacitación y difusión"],
   ["4. Operación", "Producción", "Monitoreo, respaldo y mantención; SLA cumplido"],
 ]),
 P("Las actividades clave incluyen preparar el servidor (Linux + Nginx + Python + Uvicorn), crear la base sgsi, compilar la SPA, configurar HTTPS/TLS y rate limiting, definir SGSI_SECRET_KEY y SGSI_SMTP_*, y capacitar a los cinco roles."),
]

C["Gestión de disponibilidad"] = [
 P("El objetivo de disponibilidad es ≥ 99 % mensual en horario administrativo, tanto para el SGSI como para el formulario público. La gestión de disponibilidad contempla monitoreo continuo del endpoint /api/health, medición mensual del uptime, análisis de causa raíz, acciones correctivas y reporte mensual al encargado de ciberseguridad. Las ventanas de mantenimiento se planifican con ≥ 48 h de anticipación."),
]

C["Gestión de continuidad del negocio"] = [
 P("El plan de continuidad combina medidas proactivas (respaldo diario incremental y semanal completo, copia offline, RAID1, segmentación, monitoreo y gestión de cambios) y reactivas (procedimiento de recuperación por componente). Los objetivos son **RPO ≤ 24 h** y **RTO ≤ 8 h hábiles**, con pruebas trimestrales de restauración y simulacros de recuperación. La creación de tickets no depende del correo: ante la caída de SMTP se mantiene la bandeja interna y el reintento posterior."),
]

C["Plan de mantención"] = [
 P("El plan de mantención cubre gestión de configuración (inventario y línea base de CI), gestión de cambios (estándar, normal, mayor y de emergencia, con proceso de solicitud-evaluación-aprobación-implementación-prueba-cierre) y gestión de incidentes del propio SGSI (detección, clasificación, diagnóstico, resolución, verificación y cierre, con escalamiento por niveles). Los cambios de alcance del 21-10-2026 (Mayor) y del 15-12-2026 (menor-evolutivo) quedan registrados en la línea base documental."),
]

C["Análisis de riesgos de seguridad"] = [
 P("El análisis de riesgos de seguridad considera las amenazas del OWASP Top 10, OWASP ASVS y OWASP API Security: inyección, gestión de sesión, control de acceso, carga de archivos, abuso de endpoints (rate limiting) y, para el chatbot, divulgación de información sensible ante proveedores LLM externos (OWASP LLM Top 10). El canal público es la superficie de mayor exposición y concentra la mayor cantidad de controles."),
]

C["Medidas de ciberseguridad implementadas"] = [
 B([
   "**Autenticación JWT** con hash PBKDF2 y control de acceso RBAC de cinco roles.",
   "**Cifrado en tránsito** (HTTPS/TLS) y permisos restringidos en el almacenamiento de evidencias y adjuntos.",
   "**Anonimato por diseño:** tickets sin FK a usuarios y sin registro de IP, user-agent ni token del emisor.",
   "**Protección del canal público:** rate limiting (Nginx y/o slowapi), validación/sanitización, lista blanca de adjuntos (≤ 10 MB) y errores genéricos.",
   "**Auditoría e integridad:** auditoria_usuarios y bitácora ticket_auditoria con HMAC-SHA256 encadenado.",
   "**Chatbot seguro:** motor local por defecto, LLM opcional con enmascaramiento de datos y fallback local.",
 ]),
]

C["Política de privacidad y tratamiento de datos"] = [
 P("La política de privacidad se basa en el principio de **minimización**: el formulario público no solicita ni registra datos identificatorios del denunciante, no asocia el ticket a una cuenta y no guarda la conversación del asistente. Los datos personales internos (usuarios, responsables, contactos) se gestionan con acceso mínimo por rol. Los correos de notificación contienen solo metadatos mínimos (código, tipo, severidad y enlace). Los plazos de retención de tickets y adjuntos deben ser definidos por la política institucional y el área jurídica."),
]

C["Consideraciones éticas"] = [
 P("Desde el punto de vista ético, el sistema protege la confidencialidad de las denuncias y la privacidad de los denunciantes, evita sesgos en la clasificación al mantener la decisión final en el denunciante y en el equipo, y limita la automatización a una sugerencia orientativa. Se consideró la accesibilidad del formulario y se evita la recolección de datos innecesarios, en coherencia con la legislación de protección de datos y con las buenas prácticas del sector salud."),
]

C["CONCLUSIONES"] = [
 P("El diagnóstico evidenció que el Hospital Félix Bulnes Cerda, como Operador de Importancia Vital bajo la Ley N.º 21.663, requiere centralizar la gestión de controles ISO/IEC 27001, evidencias e incidentes ANCI, y que carecía de un canal formal para reportar denuncias y de herramientas para administrar cuentas y roles. La solución propuesta e implementada comprende nueve módulos y cinco roles RBAC: el módulo Usuarios reserva a admin_sistema la administración técnica con baja lógica y auditoría, y la Ticketera permite crear reportes por formulario público anónimo, protege su confidencialidad y reserva su gestión al encargado."),
 P("La arquitectura de soporte (tres capas, monolítica modular) mantiene un registro trazable, notificaciones por correo institucional y/o bandeja interna, y conversión de tickets a incidentes formales, sin alterar los procesos asistenciales ni integrarse en tiempo real con Trakcare. El problema identificado, la solución y su arquitectura son coherentes: los módulos responden a necesidades de cumplimiento y seguridad, con anonimato, confidencialidad, auditoría y controles contra el abuso del canal público."),
 P("Con ello, se da cumplimiento al objetivo general de registrar, medir y visualizar la madurez del SGSI y gestionar incidentes conforme a la Ley 21.663. Como trabajos futuros se proponen la integración con SSO/LDAP, la integración de tickets con la mesa de ayuda, el cifrado de adjuntos en reposo, la integración con la plataforma de la ANCI cuando exista API oficial y la alta disponibilidad multi-sitio."),
]

C["REFERENCIAS BIBLIOGRÁFICAS"] = [
 P("A continuación se listan las fuentes consultadas (normas, legislación, guías y documentación técnica)."),
 N([
   "ISO/IEC. (2022). ISO/IEC 27001:2022 — Information security, cybersecurity and privacy protection — Information security management systems — Requirements.",
   "ISO/IEC. (2022). ISO/IEC 27002:2022 — Information security, cybersecurity and privacy protection — Information security controls.",
   "ISO/IEC. (2011). ISO/IEC 25010 — Systems and software engineering — Systems and software Quality Requirements and Evaluation (SQuaRE).",
   "Chile. (2024). Ley N.º 21.663 — Marco de Ciberseguridad e Infraestructura Crítica de la Información. Biblioteca del Congreso Nacional de Chile.",
   "Chile. (1999). Ley N.º 19.628 — Sobre protección de la vida privada. Biblioteca del Congreso Nacional de Chile.",
   "Chile. (2024). Ley N.º 21.719 — Modifica la Ley N.º 19.628 en materia de protección de datos personales. Biblioteca del Congreso Nacional de Chile.",
   "Agencia Nacional de Ciberseguridad. (s. f.). Taxonomía y lineamientos para el reporte de incidentes de ciberseguridad. https://www.anci.gob.cl",
   "Schwaber, K., & Sutherland, J. (2020). The Scrum Guide. https://scrumguides.org",
   "Project Management Institute. (2021). A Guide to the Project Management Body of Knowledge (PMBOK Guide) (7.ª ed.).",
   "OWASP. (2021). OWASP Top 10:2021 — The ten most critical web application security risks. https://owasp.org",
   "OWASP. (s. f.). Application Security Verification Standard (ASVS). https://owasp.org",
   "OWASP. (s. f.). OWASP API Security Top 10. https://owasp.org",
   "OWASP. (s. f.). OWASP Top 10 for Large Language Model Applications. https://owasp.org",
   "FastAPI. (s. f.). FastAPI — Modern, fast (high-performance) web framework. https://fastapi.tiangolo.com",
   "Pydantic. (s. f.). Pydantic documentation. https://docs.pydantic.dev",
   "SQLAlchemy. (s. f.). The database toolkit for Python. https://www.sqlalchemy.org",
   "PostgreSQL Global Development Group. (s. f.). PostgreSQL documentation. https://www.postgresql.org/docs/",
   "React. (s. f.). React — A JavaScript library for building user interfaces. https://react.dev",
   "Vite. (s. f.). Vite — Next generation frontend tooling. https://vite.dev",
   "TypeScript. (s. f.). TypeScript documentation. https://www.typescriptlang.org",
   "Python Software Foundation. (s. f.). Python documentation. https://docs.python.org",
   "IEEE. (1998). IEEE Std 830-1998 — Recommended practice for software requirements specifications.",
   "ISO/IEC. (2018). ISO/IEC 20000-1 — Information technology — Service management — Part 1: Service management system requirements.",
   "AXELOS. (2019). ITIL Foundation: ITIL 4 Edition.",
   "NIST. (2020). NIST SP 800-53 Rev. 5 — Security and privacy controls for information systems and organizations.",
   "InterSystems. (s. f.). TrakCare unified healthcare information system. https://www.intersystems.com",
 ]),
]

C["ANEXOS"] = [
 P("Los anexos reúnen el material complementario del proyecto: código fuente, resultados de pruebas, planificación y evidencia de despliegue."),
]

C["Código fuente completo"] = [
 P("El código fuente completo se encuentra en el repositorio del proyecto (backend sgsi/backend y frontend sgsi/frontend), con el detalle de ejecución en sgsi/README.md. Se incluyen como extractos clave los routers de usuarios, tickets y public_tickets, el módulo asistente.py, el módulo auditoria_tickets.py y la importación CSV de incidentes."),
]

C["Encuestas y resultados estadísticos"] = [
 P("Los resultados de validación (UAT) y las métricas de adopción se documentan a partir de los datos de prueba del sistema. Las encuestas formales a usuarios y los resultados estadísticos de producción se incorporarán una vez desplegada la solución y autorizado su uso por el hospital."),
]

C["Certificados de pruebas"] = [
 P("Se adjuntan como evidencia los resultados de ejecución de las pruebas (Pytest para CP-27 a CP-50, typecheck y build de frontend) y la aprobación UAT del encargado de ciberseguridad, conforme a los criterios de salida del plan de pruebas."),
]

C["Carta Gantt final ejecutada"] = [
 P("La carta Gantt final registra las siete fases (formulación, diseño, sprint Usuarios, sprint Ticketera, pruebas, documentación y cierre), los hitos EF2 (09-10-2026), aprobación del cambio mayor (21-10-2026), módulo Usuarios (06-11-2026), módulo Ticketera (20-11-2026), UAT (04-12-2026), ES2 (11-12-2026) y la evolución de chatbot/auditoría (15-12-2026)."),
]

C["Evidencia de despliegue en producción"] = [
 P("La evidencia de despliegue comprende la configuración de los servidores APP-01/DB-01/NAS-01, la habilitación del formulario público en la red interna, la configuración del relay SMTP y del rate limiting, la creación segura del usuario admin_sistema inicial y las pruebas de disponibilidad del canal público. Estos elementos se incorporan al cierre de la puesta en producción."),
]

# ---------- fill title / subtitle / metadata ----------
def set_para_text(p, text, style=None):
    if style is not None:
        p.style = doc.styles[style]
    # clear existing runs
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    add_runs(p, text)

paras = [Paragraph(c, doc) for c in doc.element.body.iterchildren() if isinstance(c, CT_P)]

title_p = None
subtitle_p = None
for p in paras:
    if p.style.name == "Title" and title_p is None:
        title_p = p
    elif p.style.name == "Subtitle" and subtitle_p is None:
        subtitle_p = p

if title_p is not None:
    set_para_text(title_p, "Sistema de Gestión de Seguridad de la Información (SGSI)")
if subtitle_p is not None:
    set_para_text(subtitle_p, "Informe Final de Proyecto de Título — Hospital Félix Bulnes Cerda")

# metadata paragraph: use the first empty Normal paragraph after subtitle
meta_p = None
seen_sub = False
for p in paras:
    if p is subtitle_p:
        seen_sub = True
        continue
    if seen_sub and p.style.name == "Normal":
        meta_p = p
        break
if meta_p is not None:
    set_para_text(meta_p,
        "Proyecto de Título TIHI84 · INACAP\nEquipo: Priscila Bahamóndez (Líder) + 2 integrantes\nAcadémico guía: Luis Bravo\nMandante: Miguel Godoy — Encargado de Ciberseguridad, Hospital Félix Bulnes Cerda\nFecha: 15 de diciembre de 2026",
        style="bajada - descripción")

# ---------- content insertion ----------
def build_content(content):
    els = []
    for block in content:
        t = block.get("t")
        if t == "p":
            p = doc.add_paragraph(style=block.get("style", "Estilo3"))
            add_runs(p, block.get("text", ""))
            els.append(p._p)
        elif t == "b":
            for item in block.get("items", []):
                p = doc.add_paragraph(style=block.get("style", "Estilo3"))
                add_runs(p, "• " + item)
                els.append(p._p)
        elif t == "n":
            for idx, item in enumerate(block.get("items", []), 1):
                p = doc.add_paragraph(style=block.get("style", "Estilo3"))
                add_runs(p, f"{idx}. {item}")
                els.append(p._p)
        elif t == "t":
            headers = block["headers"]
            rows = block["rows"]
            tbl = doc.add_table(rows=1, cols=len(headers))
            hdr = tbl.rows[0].cells
            for c, htext in enumerate(headers):
                cp = hdr[c].paragraphs[0]
                add_runs(cp, htext)
                for r in cp.runs:
                    r.bold = True
            for row in rows:
                cells = tbl.add_row().cells
                for c, val in enumerate(row):
                    add_runs(cells[c].paragraphs[0], str(val))
            try:
                tbl.style = doc.styles[block.get("style", "TABLA INACAP 2019")]
            except Exception:
                try:
                    tbl.style = doc.styles["Table Grid"]
                except Exception:
                    pass
            els.append(tbl._tbl)
        elif t == "empty":
            p = doc.add_paragraph(style="Normal")
            els.append(p._p)
    return els

# Rebuild list of paragraphs (after metadata edits, the body children are unchanged in count)
paras = [Paragraph(c, doc) for c in doc.element.body.iterchildren() if isinstance(c, CT_P)]

HEAD_STYLES = {"Título1", "Subtitulo1"}
REMOVE = {
    "(Vinculación explícita: problema → solución → impacto → objetivos alcanzados)",
    "(Estilo IEEE o APA – mínimo 25 fuentes: 60% académicas, 40% técnicas/industriales)",
    "(enlace a repositorio + extractos clave)",
    "(UAT, performance)",
}
missing = []
removed = []
i = 0
while i < len(paras):
    p = paras[i]
    if p.style.name in HEAD_STYLES:
        key = norm(p.text)
        content = C.get(key)
        # find next heading
        j = i + 1
        while j < len(paras) and paras[j].style.name not in HEAD_STYLES:
            j += 1
        # remove placeholder paragraphs between i and j
        for k in range(i + 1, j):
            el = paras[k]._p
            el.getparent().remove(el)
        if not key:
            p._p.getparent().remove(p._p)
            removed.append("<empty heading>")
        elif key in REMOVE:
            p._p.getparent().remove(p._p)
            removed.append(key)
        elif content is not None:
            anchor = p._p
            for el in build_content(content):
                anchor.addnext(el)
                anchor = el
        else:
            if key and key not in ("Título1","Subtitulo1"):
                missing.append(key)
        i = j
    else:
        i += 1

# trim heading whitespace for clean display
for c in doc.element.body.iterchildren():
    if isinstance(c, CT_P):
        hp = Paragraph(c, doc)
        if hp.style.name in HEAD_STYLES:
            t = hp.text
            if t != t.strip():
                runs = hp.runs
                if runs:
                    runs[0].text = t.strip()
                    for r in runs[1:]:
                        r._r.getparent().remove(r._r)

doc.save(OUT)
print("SAVED:", OUT)
print("Removed headings:", len(removed))
for m in removed:
    print("  [removed]", m)
print("Missing content keys:", len(missing))
for m in missing:
    print("  -", m)
