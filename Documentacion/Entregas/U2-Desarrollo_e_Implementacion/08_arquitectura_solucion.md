# 8. Diagrama de arquitectura de la solución

> **Entregable 8 — Evaluación Sumativa 2 (ES2), Unidad 2 (Desarrollo e Implementación)**
> **Proyecto:** SGSI — Sistema de Gestión de Seguridad de la Información
> **Mandante:** Hospital Félix Bulnes Cerda (Miguel Godoy, Encargado de Ciberseguridad)
> **Criterio evaluado:** `2.1.2.8` — Diagrama de arquitectura de la solución, especificando los
> componentes de infraestructura TI, tanto de **software** como de **hardware**.

Este entregable presenta la **arquitectura de la solución** en 3 capas (presentación, aplicación y
datos) más los **servicios transversales**, indicando para cada componente de software el
**hardware** sobre el que se ejecuta, así como las **interfaces** entre capas. El canal público de
tickets no requiere autenticación, pero se expone solo a través de la red interna del hospital; las
rutas de negocio restantes mantienen autenticación y autorización RBAC.

---

## 8.1 Descripción de la arquitectura

Se adopta una **arquitectura monolítica modular en 3 capas** (estilo cliente-servidor), adecuada al
alcance del proyecto: una sola institución, volumen transaccional bajo, equipo de 3 estudiantes y
plazo de un semestre. Las capas son:

| Capa | Software | Hardware |
|---|---|---|
| **Presentación** | Navegador web + SPA (React + TypeScript + Vite + Recharts) | 4 estaciones de trabajo (8 GB RAM · SSD) |
| **Aplicación** | Nginx (proxy inverso) + Uvicorn/FastAPI (módulos de negocio, seguridad y ORM) | APP-01 (2 vCPU · 4 GB RAM · 40 GB SSD) |
| **Datos** | PostgreSQL + sistema de archivos de evidencias | DB-01 (2 vCPU · 4 GB RAM · 100 GB RAID1) y NAS-01 (100+ GB) |
| **Transversales** | Seguridad (HTTPS/JWT/RBAC), monitoreo y respaldo | FW-01/FW-02 y BK-01 |

---

## 8.2 Diagrama de arquitectura (Mermaid)

```mermaid
flowchart TB
    subgraph CAPA1["Capa de presentación (hardware: 4 estaciones de trabajo)"]
        NAV["Navegador web · usuarios autenticados"]
        SPA["SPA React + TypeScript<br>páginas · componentes · Recharts · api.ts"]
        PUB["Funcionario del hospital · reportante sin autenticación"]
        NAV --> SPA
    end

    subgraph CAPA2["Capa de aplicación — APP-01 (2 vCPU · 4 GB · 40 GB SSD)"]
        NGINX["Nginx (proxy inverso + estáticos SPA)"]
        API["FastAPI / Uvicorn · routers auth, usuarios, tickets, public_tickets"]
        MODULOS["9 módulos de negocio: controles · evidencias · madurez · incidentes · terceros · personas · reportes · usuarios · ticketera"]
        SEG["security.py (JWT/PBKDF2) · deps.py (RBAC)"]
        NEG["services.py · notificaciones.py (bandeja + SMTP asíncrono/reintentos) · adjuntos · SQLAlchemy · Pydantic"]
        BOT["asistente.py · chatbot stateless: sugiere categoría y severidad (motor local; LLM opcional)"]
        AUD["auditoria_tickets.py · bitácora con HMAC encadenado"]
        NGINX --> API
        API --> BOT
        API --> AUD
        API --> MODULOS
        API --> SEG
        API --> NEG
    end

    subgraph CAPA3["Capa de datos — DB-01 y NAS-01"]
        DB[("PostgreSQL (DB-01)")]
        FS[("Sistema de archivos: evidencias (NAS-01)")]
    end

    subgraph TRANS["Servicios transversales"]
        SEC["Seguridad (HTTPS · JWT · RBAC)"]
        MON["Monitoreo"]
        BK["Respaldo (BK-01) · BD + adjuntos"]
        SMTP["Relay SMTP institucional existente (SMTP-01)"]
        LLM["API LLM compatible con OpenAI (opcional, desactivada por defecto)"]
    end

    SPA -->|"HTTPS 443 · rutas privadas (JWT)"| NGINX
    PUB -->|"HTTPS 443 · /reportar sin login"| NGINX
    NGINX -->|"POST /api/public/tickets · limit_req"| API
    NEG -->|"SQLAlchemy · TCP 5432"| DB
    MODULOS -->|"carga/descarga · evidencias/tickets/"| FS
    NEG -->|"SMTP 587 STARTTLS · no bloqueante"| SMTP
    NGINX -->|"POST /api/public/tickets/asistente · limit_req"| API
    BOT -.->|"HTTPS · opcional · texto enmascarado"| LLM
    AUD -->|"SQLAlchemy · ticket_auditoria"| DB
    SEC -.-> CAPA2
    MON -.-> CAPA2
    BK -.-> DB
```

---

## 8.3 Componentes de software y su hardware

| Componente de software | Descripción | Hardware de soporte |
|---|---|---|
| SPA (React + TS + Vite) | Interfaz de usuario con gráficos de madurez | Estaciones de trabajo (navegador) |
| Nginx | Sirve la SPA compilada y hace de proxy inverso hacia la API | APP-01 |
| FastAPI/Uvicorn | API REST con 9 módulos de negocio; rutas públicas y privadas separadas | APP-01 |
| Router `usuarios` | CRUD y auditoría de usuarios; acceso exclusivo de `admin_sistema` | APP-01 |
| Routers `tickets` / `public_tickets` | Bandeja protegida para `encargado` y creación pública sin JWT en `/api/public/tickets` | APP-01 |
| `security.py` / `deps.py` | Autenticación JWT + hash PBKDF2 + control de acceso RBAC | APP-01 |
| `services.py` / `notificaciones.py` | Reglas de negocio; bandeja interna y envío SMTP asíncrono con reintentos, sin bloquear la creación del ticket | APP-01 |
| ORM SQLAlchemy + Pydantic | Mapeo de entidades y validación de esquemas | APP-01 |
| PostgreSQL | Base de datos relacional (SQLite en desarrollo) | DB-01 |
| Sistema de archivos | Evidencias y adjuntos de tickets en `evidencias/tickets/`, con permisos restringidos | NAS-01 |
| `asistente.py` | Chatbot del formulario público: motor de reglas local (por defecto) o proveedor LLM opcional con enmascaramiento de datos personales; no persiste conversaciones | APP-01 |
| `auditoria_tickets.py` | Bitácora de auditoría por ticket con HMAC-SHA256 encadenado y línea de tiempo pública | APP-01 |
| Relay SMTP institucional | Servicio existente para notificar al equipo; mensaje limitado a código, tipo, severidad y enlace | SMTP-01 (hospital) |
| Firewalls | Filtrado de tráfico entre zonas | FW-01 / FW-02 |
| Respaldo | Copias de BD y evidencias | BK-01 |

---

## 8.4 Interfaces entre componentes

| Interfaz | Origen → Destino | Protocolo/Formato |
|---|---|---|
| Cliente → Aplicación privada | SPA → Nginx/FastAPI | HTTPS 443 · JSON REST · JWT para rutas protegidas |
| Formulario público → API | Navegador de la LAN → Nginx → `POST /api/public/tickets` | HTTPS 443 · JSON/multipart · sin JWT; limitación de solicitudes en Nginx |
| Proxy → API | Nginx → Uvicorn | HTTP interno (localhost) |
| Aplicación → Datos | SQLAlchemy → PostgreSQL | TCP 5432 · SQL |
| Aplicación → Archivos | Módulos de evidencias/tickets → NAS | SMB3 TCP 445 o NFS TCP 2049, según regla aprobada; carpeta de tickets separada |
| Formulario público → Asistente | Navegador de la LAN → Nginx → `POST /api/public/tickets/asistente` | HTTPS 443 · JSON · sin JWT; stateless; límite de solicitudes propio (`SGSI_PUBLIC_ASSISTANT_RATE_LIMIT`) |
| Asistente → API LLM (opcional) | `asistente.py` en APP-01 → proveedor configurado | HTTPS · `chat/completions` compatible con OpenAI; solo con `SGSI_CHATBOT_PROVIDER=llm`; texto enmascarado y *fallback* local |
| Aplicación → Correo | `notificaciones.py` en APP-01 → SMTP-01 | SMTP TCP 587 con STARTTLS; salida restringida al relay |
| Autenticación | Cliente → `auth` | Token JWT requerido en rutas privadas; excepción solo para el formulario público y consulta anónima de estado |
| Respaldo | BK-01 → DB/NAS | Agente de backup programado |

---

## 8.5 Decisiones de arquitectura

1. **Monolito modular (no microservicios):** menor complejidad de despliegue y mantenimiento, sin
   renunciar a la separación por módulo de negocio (cada dominio queda encapsulado y es reemplazable
   a futuro).
2. **API REST documentada (OpenAPI/Swagger):** facilita pruebas y auditoría del SGSI.
3. **Base de datos intercambiable (SQLAlchemy):** SQLite para desarrollo/demostración y PostgreSQL en
   producción, sin modificar código (variable `SGSI_DATABASE_URL`).
4. **Sin integración en línea con Trakcare ni con la ANCI:** el SGSI es un sistema de apoyo; evita
   exponer el sistema clínico crítico.
5. **ADR-05 — Tickets anónimos sin FK a usuarios:** la tabla `tickets` no referencia a `usuarios` ni guarda
   identidad, IP o user-agent del emisor. La trazabilidad se realiza con código, fecha y estado; los adjuntos
   se almacenan en una carpeta restringida. Esta decisión prioriza anonimato y minimización de datos.
6. **ADR-06 — Endpoint público acotado y protegido:** se permite el acceso sin autenticación únicamente a las rutas
   públicas definidas (`POST /api/public/tickets`, categorías y consulta por código). El acceso se limita a la
   LAN hospitalaria; Nginx aplica rate limiting y la API valida y sanitiza entradas/adjuntos. El resto de la API
   exige JWT y autorización RBAC.
7. **ADR-07 — Notificación asíncrona y tolerante a fallos:** registrar el ticket no depende de la disponibilidad
   de SMTP. Se conserva la notificación interna y se reintenta el correo; se envían solo metadatos mínimos,
   sin contenido sensible, para evitar pérdida de reportes y exposición de denuncias.
8. **ADR-08 — Chatbot de apoyo local por defecto, LLM externo opcional:** el asistente que ayuda a elegir
   categoría y severidad se implementa como motor de reglas determinista dentro de la propia API, de modo que
   ningún relato de denuncia sale del hospital. Un proveedor LLM (cualquier API compatible con OpenAI, incluso
   un modelo local) puede activarse por configuración; en ese caso se enmascaran correos, RUT, teléfonos e IP,
   hay *timeout* y *fallback* automático al motor local. El asistente es *stateless*: la conversación vive en el
   navegador y no se guarda ni se escribe en logs. La sugerencia es orientativa y nunca reemplaza la decisión
   del denunciante ni la evaluación del equipo.
9. **ADR-09 — Auditoría con hash encadenado y sin identidad del denunciante:** cada hito del ticket se registra
   en `ticket_auditoria` con un HMAC que incorpora el evento anterior, lo que permite detectar alteraciones
   posteriores. Se registra al funcionario del equipo que accede o gestiona, pero del denunciante solo un tipo
   genérico («denunciante»), sin IP ni user-agent. La línea de tiempo pública expone únicamente hitos genéricos,
   sin nombres del equipo ni contenido del caso.

---

## 8.6 Archivos `.drawio` generados

| Archivo | Diagrama |
|---|---|
| `08_arquitectura/08a_arquitectura_solucion.drawio` | Arquitectura de la solución (3 capas + transversales); pendiente incorporar `asistente.py`, `auditoria_tickets.py` y el LLM opcional. |

> **Nota:** para íconos de componentes específicos, en draw.io usa las bibliotecas **"UML"** o
> **"Redes"** (`+ Más formas → Software/Redes`).
