"""Genera el Manual de Instalación del SGSI (DOCX y PDF)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from manual_docx import ManualBuilder, build_manual  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "Documentacion" / "Entregas"
OUT = DOCS / "Manuales"
DOCX = OUT / "Manual_de_Instalacion_SGSI.docx"
PDF = OUT / "Manual_de_Instalacion_SGSI.pdf"
VERSION = "1.0"
DATE = "Diciembre de 2026"

ARQ = DOCS / "U2-Desarrollo_e_Implementacion" / "08_arquitectura" / "08a_arquitectura_solucion.drawio.png"
INFRA = DOCS / "U2-Desarrollo_e_Implementacion" / "07_infraestructura" / "07a_infraestructura.drawio.png"


def build(pages):
    m = ManualBuilder(
        DOCX,
        "Manual de Instalación — SGSI",
        "Manual de Instalación · SGSI",
        VERSION,
        DATE,
        ROOT / "sgsi" / "frontend" / "public" / "logo-hfb.png",
    )

    m.cover(
        "Hospital Clínico Félix Bulnes Cerda",
        "Manual de\nInstalación",
        "Sistema de Gestión de Seguridad de la Información (SGSI)\nPrerrequisitos y puesta en marcha",
        [
            ("Elaborado por", "Priscila Bahamondez"),
            ("Mandante", "Miguel Godoy — Encargado de Ciberseguridad"),
            ("Programa", "Proyecto de Título TIHI84 · INACAP"),
            ("Institución", "Hospital Clínico Félix Bulnes Cerda"),
        ],
        "Documento técnico de uso interno. Contiene procedimientos de instalación y configuración; "
        "su reproducción requiere autorización del Encargado de Ciberseguridad.",
    )

    m.page_break()
    m.document_control(
        [["1.0", "04-12-2026", "Priscila Bahamondez",
          "Versión inicial: prerrequisitos, instalación local de demostración, despliegue en "
          "producción con PostgreSQL y Nginx, verificación y operación."]],
        [["Miguel Godoy", "Encargado de Ciberseguridad", "", ""]],
        "Este manual entrega los prerrequisitos y el paso a paso para instalar el SGSI en un "
        "ambiente de desarrollo y en un ambiente de producción Linux. Se complementa con el Manual "
        "de Usuario, que describe la operación funcional.",
    )
    m.table(
        ["Documento", "Contenido", "Ubicación"],
        [
            ["Manual de Usuario SGSI", "Operación de módulos, roles y buenas prácticas", "Documentación / Manuales"],
            ["README técnico", "Estructura del código, módulos y endpoints", "sgsi/README.md"],
            ["Arquitectura de la solución", "Componentes de software y su integración", "Entregable 8"],
            ["Infraestructura", "Servidores, red y dimensionamiento", "Entregable 7"],
            ["Plan de continuidad", "RTO, RPO y recuperación", "Entregable 14"],
        ],
        [4.8, 7.8, 3.8],
        caption="Documentos relacionados",
    )
    m.table(
        ["Destinatario", "Responsabilidad"],
        [
            ["Administrador de sistemas / TI", "Preparar el servidor, instalar, configurar y operar la plataforma."],
            ["Referente Técnico", "Validar la instalación, la integración y las pruebas de aceptación."],
            ["Encargado de Ciberseguridad", "Aprobar la puesta en producción y validar accesos y datos iniciales."],
            ["Equipo del proyecto", "Mantener el código, las dependencias y la documentación de versión."],
        ],
        [5.6, 10.8],
        caption="Distribución y responsabilidades",
    )

    m.page_break()
    m.start_toc()

    # ------------------------------------------------------------------ 1
    m.h1("Introducción")
    m.lead(
        "Este manual reúne los prerrequisitos y el procedimiento completo para instalar el SGSI, "
        "verificarlo y dejarlo operativo. Está dirigido al equipo técnico responsable de la "
        "plataforma y del ambiente donde se ejecutará."
    )
    m.h2("Propósito")
    m.p(
        "Proporcionar una guía reproducible para instalar el Sistema de Gestión de Seguridad de la "
        "Información en dos escenarios: un ambiente local de desarrollo o demostración y un ambiente "
        "de producción con PostgreSQL, Nginx y HTTPS. El manual incluye la verificación de cada "
        "etapa y los procedimientos mínimos de operación, respaldo y actualización."
    )
    m.h2("Alcance")
    m.p("El documento cubre:")
    m.bullets([
        "Los prerrequisitos de hardware, sistema operativo, software, red, cuentas y certificados.",
        "La instalación local con SQLite para desarrollo, pruebas y demostración.",
        "El despliegue en producción sobre Ubuntu Server con PostgreSQL, Uvicorn y Nginx.",
        "La configuración de variables de entorno, correo SMTP, límites de solicitudes y archivos.",
        "La verificación funcional, los respaldos, la restauración, la actualización y la desinstalación.",
    ])
    m.p("Quedan fuera del alcance:")
    m.bullets([
        "La instalación de un clúster de alta disponibilidad o el aprovisionamiento automatizado en la nube.",
        "La integración con Active Directory, SSO u otros mecanismos de autenticación no implementados.",
        "La integración automática con la ANCI; el reporte legal se realiza por el canal institucional.",
        "La operación funcional de los módulos, que se describe en el **Manual de Usuario**.",
    ])
    m.h2("Público objetivo")
    m.table(
        ["Perfil", "Conocimientos esperados", "Participación"],
        [
            ["Administrador de sistemas", "Linux, systemd, Nginx, PostgreSQL, redes y TLS.", "Instala, configura y opera la plataforma."],
            ["Referente Técnico", "Lectura de logs, pruebas funcionales y API REST.", "Valida la instalación y las pruebas de aceptación."],
            ["Encargado de Ciberseguridad", "Gestión de accesos, políticas y riesgos.", "Aprueba la puesta en producción y los accesos."],
            ["Equipo de desarrollo", "Python, FastAPI, React, Git y npm.", "Mantiene el código y las dependencias."],
        ],
        [4.4, 7.2, 4.8],
        caption="Perfiles involucrados en la instalación",
    )
    m.h2("Escenarios de instalación")
    m.table(
        ["Aspecto", "Desarrollo / demostración", "Producción"],
        [
            ["Uso", "Pruebas, capacitación y defensa del proyecto.", "Operación institucional del SGSI."],
            ["Base de datos", "SQLite local (`backend/data/sgsi.db`).", "PostgreSQL 16 en DB-01 o instancia administrada."],
            ["Servidor web", "Vite en el puerto 5173.", "Nginx con HTTPS en el puerto 443."],
            ["API", "Uvicorn en el puerto 8000.", "Uvicorn en 127.0.0.1:8000, administrado por systemd."],
            ["Datos iniciales", "`python -m app.seed` con datos de demostración.", "Cuenta administradora y catálogo cargado de forma controlada."],
            ["TLS", "No requerido.", "Obligatorio, con certificado institucional o Let's Encrypt."],
            ["Audiencia", "Equipo del proyecto.", "TI, Encargado de Ciberseguridad y usuarios finales."],
        ],
        [3.8, 6.2, 6.4],
        caption="Escenarios cubiertos por el manual",
    )
    m.h2("Convenciones del manual")
    m.table(
        ["Convención", "Significado"],
        [
            ["Bloque de código gris", "Comando o archivo de configuración para copiar y ejecutar."],
            ["`<...>`", "Valor que debe reemplazar por uno propio, por ejemplo `<DOMINIO>` o `<CLAVE_DB>`."],
            ["`sudo`", "Comando que requiere privilegios de administrador."],
            ["**Nota**", "Información complementaria o recomendación."],
            ["**Advertencia**", "Acción con riesgo de pérdida de datos o interrupción del servicio."],
            ["☐", "Elemento de verificación en las listas de comprobación."],
        ],
        [4.4, 12.0],
        caption="Convenciones de formato",
    )
    m.callout(
        "Antes de comenzar:",
        "ejecute todas las etapas en un ambiente de pruebas antes de repetirlas en producción. "
        "Mantenga un respaldo y una ventana de mantenimiento acordada con el hospital.",
        "warning",
    )

    # ------------------------------------------------------------------ 2
    m.h1("Arquitectura del despliegue")
    m.h2("Componentes de la solución")
    m.table(
        ["Componente", "Tecnología", "Función en el despliegue"],
        [
            ["Frontend (SPA)", "React 18 + TypeScript + Vite", "Interfaz de usuario; se compila a archivos estáticos en `frontend/dist`."],
            ["API", "Python 3.11+ + FastAPI + Uvicorn", "Lógica de negocio, autenticación JWT, RBAC y endpoints REST."],
            ["Base de datos", "PostgreSQL 16 (o SQLite en desarrollo)", "Persistencia de usuarios, controles, incidentes, terceros, personas, tickets y auditoría."],
            ["Archivos", "Sistema de archivos del servidor", "Evidencias de controles y adjuntos de tickets."],
            ["Servidor web", "Nginx", "Publica la SPA, actúa como proxy inverso de `/api` y aplica límites de tasa."],
            ["Servicio", "systemd", "Mantiene Uvicorn activo, lo reinicia y captura sus logs en journald."],
            ["Correo", "SMTP institucional", "Notificación de tickets al equipo de ciberseguridad (opcional)."],
            ["Respaldos", "pg_dump + archivos + configuración", "Recuperación de base de datos, evidencias y adjuntos."],
        ],
        [3.6, 5.4, 7.4],
        caption="Componentes de la solución",
    )
    m.h2("Arquitectura de software")
    m.image(ARQ, "Arquitectura de la solución: presentación, aplicación, datos y servicios transversales.", 15.2)
    m.p(
        "La SPA se ejecuta en el navegador y consume la API mediante HTTPS. La API concentra la "
        "lógica y accede a PostgreSQL y al sistema de archivos. Las notificaciones por correo se "
        "envían de forma asíncrona, de modo que un fallo de SMTP no impide registrar un ticket."
    )
    m.h2("Infraestructura de referencia")
    m.image(INFRA, "Infraestructura de referencia del SGSI en el hospital.", 16.4)
    m.p(
        "El despliegue de referencia utiliza un servidor de aplicaciones (APP-01) con Nginx y "
        "Uvicorn, un servidor de base de datos (DB-01) con PostgreSQL, almacenamiento para "
        "evidencias y adjuntos (NAS-01), un servidor de respaldo (BK-01) y el relay SMTP "
        "institucional. Las capacidades son referenciales y deben validarse con TI."
    )
    m.h2("Puertos y comunicaciones")
    m.table(
        ["Origen", "Destino", "Puerto / protocolo", "Uso"],
        [
            ["Estaciones de trabajo", "APP-01", "TCP 443 (HTTPS)", "Acceso a la SPA, API y formulario público."],
            ["Nginx (APP-01)", "Uvicorn (localhost)", "TCP 8000", "Proxy interno de `/api`; no se expone a la red."],
            ["APP-01", "DB-01", "TCP 5432", "Conexión SQLAlchemy a PostgreSQL."],
            ["APP-01", "SMTP-01", "TCP 587 (STARTTLS) o 465 (SSL)", "Envío de notificaciones de tickets."],
            ["Administrador", "APP-01", "TCP 22 (SSH)", "Administración y mantenimiento."],
            ["APP-01", "Repositorio / Internet", "TCP 443", "Descarga de dependencias durante la instalación (puede usar un espejo interno)."],
            ["APP-01 / DB-01", "Servidor NTP", "UDP 123", "Sincronización horaria; crítica para plazos legales y tokens."],
        ],
        [4.0, 3.4, 4.6, 4.4],
        caption="Puertos y comunicaciones requeridos",
    )
    m.callout(
        "Zona horaria:",
        "el servidor debe operar en `America/Santiago` y con NTP activo. Los plazos de la Ley "
        "N.º 21.663 y la validez de los tokens dependen de una hora correcta.",
        "warning",
    )
    m.h2("Flujo de una solicitud")
    m.steps([
        "El navegador solicita `https://<DOMINIO>/` y Nginx entrega `index.html` y los archivos estáticos de la SPA.",
        "La SPA llama a `/api/...`; Nginx reenvía la solicitud a `127.0.0.1:8000` conservando la ruta.",
        "FastAPI valida el token JWT y el rol, ejecuta la lógica y consulta PostgreSQL mediante SQLAlchemy.",
        "Si la operación involucra archivos, se escriben en `SGSI_UPLOAD_DIR` y se registra la ruta en la base de datos.",
        "Si corresponde notificar un ticket, el correo se envía en segundo plano y el ticket se confirma aunque el envío falle.",
    ])

    # ------------------------------------------------------------------ 3
    m.h1("Prerrequisitos de instalación")
    m.p(
        "Antes de instalar, confirme que el ambiente cumple los requisitos de hardware, sistema "
        "operativo, red, cuentas y respaldo. Una instalación sobre un ambiente incompleto suele "
        "fallar en etapas posteriores y es más difícil de diagnosticar."
    )
    m.h2("Hardware")
    m.table(
        ["Componente", "Mínimo", "Recomendado", "Notas"],
        [
            ["Servidor de aplicaciones (APP-01)", "2 vCPU · 4 GB RAM · 40 GB SSD", "4 vCPU · 8 GB RAM · 80 GB SSD", "Nginx, Python, Uvicorn y archivos temporales."],
            ["Servidor de base de datos (DB-01)", "2 vCPU · 4 GB RAM · 100 GB SSD", "4 vCPU · 8 GB RAM · 200 GB SSD (RAID)", "PostgreSQL 16; el crecimiento depende de evidencias y adjuntos."],
            ["Almacenamiento de archivos", "100 GB disponibles", "500 GB o cuota NAS institucional", "Evidencias y adjuntos de tickets."],
            ["Servidor de respaldo (BK-01)", "Capacidad equivalente a BD + archivos", "Según política de retención", "Respaldo externo o cinta/nube institucional."],
            ["Estación de administración", "Navegador actualizado", "Acceso por VPN y SSH con llaves", "No se requiere software adicional."],
        ],
        [4.2, 4.0, 4.2, 4.0],
        caption="Requisitos de hardware",
    )
    m.h2("Sistema operativo y software base")
    m.table(
        ["Software", "Versión mínima", "Uso", "Verificación"],
        [
            ["Ubuntu Server LTS", "22.04 o 24.04", "Sistema operativo de APP-01 y DB-01.", "`lsb_release -a`"],
            ["Python", "3.11 o superior (probado con 3.14)", "API FastAPI y scripts de administración.", "`python3 --version`"],
            ["pip y venv", "Incluidos con Python", "Aislamiento de dependencias.", "`python3 -m venv --help`"],
            ["Node.js", "20 LTS o superior", "Compilación de la SPA.", "`node --version`"],
            ["npm", "10 o superior", "Instalación de dependencias del frontend.", "`npm --version`"],
            ["Git", "2.30 o superior", "Obtención y actualización del código.", "`git --version`"],
            ["Nginx", "1.18 o superior", "Servidor web y proxy inverso.", "`nginx -v`"],
            ["PostgreSQL", "14 o superior (recomendado 16)", "Base de datos de producción.", "`psql --version`"],
            ["OpenSSL", "3.0 o superior", "Generación de secretos y verificación TLS.", "`openssl version`"],
            ["systemd", "Incluido en Ubuntu", "Gestión del servicio de la API.", "`systemctl --version`"],
            ["curl", "Cualquiera reciente", "Pruebas de salud y conectividad.", "`curl --version`"],
            ["UFW", "Incluido en Ubuntu", "Firewall del servidor.", "`ufw version`"],
        ],
        [3.6, 5.0, 4.6, 3.2],
        caption="Software base requerido",
    )
    m.h2("Red, DNS y certificados")
    m.bullets([
        "Un nombre DNS interno o público para la aplicación, por ejemplo `sgsi.hospital.local`, resuelto desde las estaciones de trabajo.",
        "Conectividad desde las estaciones al puerto 443 de APP-01 y desde APP-01 a DB-01 (5432) y al relay SMTP (587/465).",
        "Certificado TLS emitido por la CA institucional o por Let's Encrypt. Para Let's Encrypt, el nombre debe ser resoluble desde Internet y el puerto 80 debe estar disponible durante la emisión.",
        "Reglas de firewall aprobadas por TI antes de la ventana de instalación.",
        "Sincronización horaria (NTP) activa en APP-01 y DB-01.",
        "Si existe un proxy corporativo para salidas, configure `HTTP_PROXY`/`HTTPS_PROXY` solo durante la instalación de dependencias.",
    ])
    m.h2("Cuentas y permisos")
    m.table(
        ["Cuenta", "Tipo", "Uso", "Requisito"],
        [
            ["Cuenta de administrador del servidor", "sudo", "Instalación y configuración.", "Acceso SSH con llave; contraseña robusta."],
            ["`sgsi`", "Usuario de servicio", "Ejecuta la API y es dueño del código y los datos.", "Sin shell interactiva; sin sudo."],
            ["`sgsi_app`", "Rol de PostgreSQL", "Conexión de la aplicación a la base de datos.", "Contraseña robusta; solo permisos sobre la base `sgsi`."],
            ["Cuenta SMTP", "Servicio de correo", "Envío de notificaciones.", "Credenciales y relay autorizados por TI."],
            ["Cuenta administradora del SGSI", "Aplicación", "Primer acceso y administración de usuarios.", "Contraseña inicial de al menos 12 caracteres."],
        ],
        [4.4, 3.4, 4.8, 3.8],
        caption="Cuentas y permisos requeridos",
    )
    m.callout(
        "Separación de funciones:",
        "no utilice la cuenta `admin` del sistema operativo para ejecutar la aplicación ni la cuenta "
        "`admin_sistema` del SGSI para tareas operativas de TI. Cada cuenta debe tener un uso y un "
        "responsable identificables.",
        "info",
    )
    m.h2("Base de datos")
    m.p(
        "Para producción se requiere PostgreSQL. SQLite se reserva para desarrollo y demostración, "
        "porque no soporta bien la concurrencia ni el crecimiento del sistema."
    )
    m.bullets([
        "Base de datos `sgsi` con codificación UTF-8.",
        "Rol `sgsi_app` con permisos de propietario sobre la base (o permisos equivalentes de DDL y DML).",
        "Conexión por TCP en `127.0.0.1:5432` si la base está en el mismo servidor, o por la IP interna de DB-01 si está separada.",
        "Respaldo inicial y política de retención definida antes de cargar datos reales.",
        "Zona horaria de la base y del servidor alineadas con `America/Santiago`.",
    ])
    m.h2("Correo institucional")
    m.p(
        "El envío de correo es opcional: si no se configura SMTP, la notificación por correo se "
        "simula y la bandeja interna sigue funcionando. Para habilitarlo, solicite a TI:"
    )
    m.bullets([
        "Host y puerto del relay (587 con STARTTLS o 465 con SSL).",
        "Usuario y contraseña de la cuenta de servicio, o autorización por IP del servidor.",
        "Dirección remitente (`SGSI_SMTP_FROM`) y destinatarios (`SGSI_SMTP_TO`).",
        "Regla de firewall desde APP-01 al relay.",
        "Confirmación de que el correo no se marcará como spam (SPF, DKIM o allowlist interna).",
    ])
    m.h2("Almacenamiento y respaldo")
    m.bullets([
        "Directorio de datos con espacio suficiente para evidencias y adjuntos: `/var/lib/sgsi`.",
        "Permisos restringidos al usuario `sgsi` y al grupo `sgsi`.",
        "Respaldo de base de datos, archivos y configuración (sin secretos en texto plano) antes de la puesta en producción.",
        "Prueba de restauración en un ambiente de staging antes de confiar en el respaldo.",
        "Monitoreo de espacio libre; una subida masiva de adjuntos puede llenar el disco.",
    ])
    m.h2("Estaciones de trabajo")
    m.table(
        ["Requisito", "Detalle"],
        [
            ["Navegador", "Chrome, Edge o Firefox actualizado; Safari 16 o superior."],
            ["Resolución", "1366 × 768 como mínimo; 1920 × 1080 recomendado."],
            ["Conectividad", "Acceso a la red institucional o VPN; el formulario público puede publicarse solo en la red interna."],
            ["Programas auxiliares", "Lector de PDF y planilla de cálculo para los reportes CSV."],
        ],
        [4.4, 12.0],
        caption="Requisitos de las estaciones de trabajo",
    )
    m.h2("Conocimientos y accesos requeridos")
    m.p("El equipo instalador debe contar con:")
    m.bullets([
        "Acceso SSH con privilegios sudo a APP-01 y, si corresponde, a DB-01.",
        "Acceso a la consola de administración del firewall y del DNS institucional.",
        "Capacidad de solicitar o instalar el certificado TLS.",
        "Acceso a la cuenta o al relay SMTP autorizado.",
        "Acceso al repositorio de código y a las credenciales de despliegue.",
        "Conocimientos de Linux, systemd, Nginx, PostgreSQL y diagnóstico de redes.",
    ])
    m.h2("Checklist de prerrequisitos")
    m.checklist([
        "Servidor APP-01 con Ubuntu Server LTS instalado y actualizado.",
        "Servidor DB-01 con PostgreSQL 14+ operativo (o instancia administrada equivalente).",
        "Nombre DNS de la aplicación definido y resuelto.",
        "Certificado TLS emitido o solicitud aprobada.",
        "Reglas de firewall para 443, 5432 y 587/465 aprobadas.",
        "NTP activo y zona horaria `America/Santiago` configurada.",
        "Usuario de servicio `sgsi` y directorios `/opt/sgsi`, `/var/lib/sgsi` y `/etc/sgsi` creados.",
        "Rol y base de datos PostgreSQL creados con contraseña robusta.",
        "Acceso al repositorio del proyecto verificado.",
        "Python 3.11+, Node.js 20+, npm, Git y Nginx instalados.",
        "Relay SMTP y destinatarios definidos (o decisión de operar sin correo).",
        "Política de respaldo y retención acordada con TI.",
        "Ventana de mantenimiento y responsables aprobados.",
        "Plan de reversión y respaldo previo disponibles.",
    ])
    m.h2("Verificación de prerrequisitos")
    m.p("Ejecute los siguientes comandos en APP-01 y registre el resultado en la bitácora de instalación.")
    m.code(
        "lsb_release -a\n"
        "python3 --version\n"
        "node --version\n"
        "npm --version\n"
        "git --version\n"
        "nginx -v\n"
        "psql --version\n"
        "openssl version\n"
        "timedatectl\n"
        "systemctl is-active postgresql nginx\n"
        "curl --version | head -1",
        "Verificación de versiones y servicios",
    )
    m.callout(
        "Si alguna versión no cumple el mínimo:",
        "actualice el componente antes de continuar. No instale el SGSI sobre versiones obsoletas de "
        "Python, Node.js o PostgreSQL; las dependencias pueden fallar de forma difícil de diagnosticar.",
        "warning",
    )

    # ------------------------------------------------------------------ 4
    m.h1("Instalación para desarrollo y demostración")
    m.p(
        "Este escenario permite ejecutar el SGSI en un computador o servidor de pruebas con SQLite. "
        "Es el adecuado para capacitación, demostración y defensa del proyecto. **No debe usarse como "
        "ambiente de producción.**"
    )
    m.h2("Obtener el código fuente")
    m.p("Clone el repositorio institucional o descomprima el entregable. La raíz contiene la carpeta `sgsi/`.")
    m.code(
        "git clone <URL_DEL_REPOSITORIO> sgsi-repo\n"
        "cd sgsi-repo\n"
        "ls -la\n"
        "# Debe existir la carpeta sgsi/ con backend/ y frontend/",
        "Obtención del código",
    )
    m.h2("Preparar el backend")
    m.code(
        "cd sgsi/backend\n"
        "python3 -m venv .venv\n"
        "source .venv/bin/activate          # En Windows: .venv\\Scripts\\activate\n"
        "python -m pip install --upgrade pip\n"
        "pip install -r requirements.txt",
        "Creación del entorno virtual e instalación de dependencias",
    )
    m.p(
        "Las dependencias del backend son FastAPI, Uvicorn, SQLAlchemy, PyJWT y python-multipart. "
        "El entorno virtual evita conflictos con otros proyectos del equipo."
    )
    m.h2("Cargar datos de demostración")
    m.code(
        "python -m app.seed",
        "Creación de la base SQLite y carga de datos de demostración",
    )
    m.p(
        "El comando crea `backend/data/sgsi.db` y carga usuarios, 20 controles ISO/IEC 27001, "
        "incidentes, terceros, controles de personas y tickets de ejemplo. Es idempotente respecto "
        "de los usuarios base: si la base ya contiene datos, no la sobrescribe."
    )
    m.callout(
        "La contraseña de los usuarios de demostración es `demo123`:",
        "no utilice estas cuentas ni esta contraseña en producción. El detalle de los usuarios está "
        "en la sección 4.7.",
        "warning",
    )
    m.h2("Preparar el frontend")
    m.p("En otra terminal, instale las dependencias y ejecute el servidor de desarrollo de Vite.")
    m.code(
        "cd sgsi/frontend\n"
        "npm install\n"
        "npm run dev",
        "Instalación y ejecución del frontend",
    )
    m.p(
        "Vite publica la aplicación en `http://localhost:5173` y redirige `/api` al backend en "
        "`http://127.0.0.1:8000`. Abra esa dirección en el navegador."
    )
    m.h2("Ejecutar el backend")
    m.p("Con el entorno virtual activo, inicie Uvicorn en el puerto 8000.")
    m.code(
        "cd sgsi/backend\n"
        "source .venv/bin/activate\n"
        "uvicorn app.main:app --reload --port 8000",
        "Ejecución del backend en desarrollo",
    )
    m.h2("Verificar la instalación")
    m.table(
        ["Verificación", "Cómo comprobarla", "Resultado esperado"],
        [
            ["API activa", "`curl http://127.0.0.1:8000/api/health`", "`{\"status\":\"ok\"}`"],
            ["Documentación OpenAPI", "Abrir `http://127.0.0.1:8000/docs`", "Swagger UI con los endpoints."],
            ["Frontend activo", "Abrir `http://localhost:5173`", "Pantalla de inicio de sesión."],
            ["Login de demostración", "Ingresar con `miguel.godoy` / `demo123`", "Redirección a la Ticketera."],
            ["Panel de resumen", "Ingresar con `patricia.silva` / `demo123`", "Panel con indicadores y gráficos."],
            ["Formulario público", "Abrir `http://localhost:5173/reportar`", "Formulario anónimo sin login."],
            ["Base de datos", "Verificar `backend/data/sgsi.db`", "Archivo creado y con datos."],
        ],
        [4.2, 7.2, 5.0],
        caption="Verificación del ambiente de demostración",
    )
    m.h2("Detener los servicios")
    m.p("Presione `Ctrl+C` en cada terminal para detener Uvicorn y Vite. Luego desactive el entorno virtual con `deactivate`.")
    m.h2("Usuarios de demostración")
    m.table(
        ["Usuario", "Contraseña", "Rol", "Acceso"],
        [
            ["`miguel.godoy`", "`demo123`", "Encargado de Ciberseguridad", "Todos los módulos de negocio y Ticketera."],
            ["`maria.perez`", "`demo123`", "Administrador de Contratos", "Escritura en Terceros; lectura en el resto."],
            ["`juan.rojas`", "`demo123`", "Referente Técnico", "Solo lectura."],
            ["`patricia.silva`", "`demo123`", "Director/a", "Solo lectura."],
            ["`admin.sistema`", "`demo123`", "Administrador de Sistema", "Solo Usuarios y auditoría."],
        ],
        [3.6, 2.6, 5.0, 5.2],
        caption="Usuarios de demostración",
    )
    m.callout(
        "Reiniciar los datos de demostración:",
        "detenga los servicios, elimine `backend/data/sgsi.db` y vuelva a ejecutar `python -m app.seed`. "
        "Si adjuntó evidencias o tickets de prueba, elimine también las carpetas correspondientes en "
        "`backend/data/evidencias/`.",
        "info",
    )

    # ------------------------------------------------------------------ 5
    m.h1("Instalación en producción")
    m.p(
        "Este procedimiento instala el SGSI en un servidor Ubuntu con PostgreSQL, Nginx y systemd. "
        "Ejecute los pasos en orden y valide cada etapa antes de continuar. Reemplace los valores "
        "entre `<...>` por los del ambiente real."
    )
    m.callout(
        "Ventana de mantenimiento:",
        "coordine la instalación con TI y con el Encargado de Ciberseguridad. Realice un respaldo del "
        "servidor antes de modificar servicios existentes y documente cada cambio de configuración.",
        "warning",
    )
    m.h2("Preparar el servidor")
    m.p("Actualice el sistema e instale los paquetes base. Confirme que el repositorio institucional esté disponible.")
    m.code(
        "sudo apt update\n"
        "sudo apt upgrade -y\n"
        "sudo apt install -y python3 python3-venv python3-pip git nginx \\\n"
        "  postgresql postgresql-contrib curl ca-certificates openssl ufw\n"
        "sudo timedatectl set-timezone America/Santiago\n"
        "timedatectl",
        "Actualización e instalación de paquetes base",
    )
    m.p(
        "Si la base de datos estará en un servidor separado, instale PostgreSQL solo en DB-01 y "
        "omita `postgresql` en APP-01. Instale Node.js 20 LTS o superior; si los repositorios de "
        "Ubuntu no ofrecen una versión adecuada, use el repositorio oficial de NodeSource o el espejo "
        "interno autorizado por TI."
    )
    m.code(
        "curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -\n"
        "sudo apt install -y nodejs\n"
        "node --version\n"
        "npm --version",
        "Instalación de Node.js 20 LTS (ejemplo)",
    )
    m.h2("Crear usuario y directorios")
    m.p("La aplicación se ejecuta con un usuario de servicio sin privilegios y con directorios dedicados.")
    m.code(
        "sudo useradd --system --create-home --shell /usr/sbin/nologin sgsi\n"
        "sudo mkdir -p /opt/sgsi /var/lib/sgsi/evidencias /etc/sgsi\n"
        "sudo chown -R sgsi:sgsi /opt/sgsi /var/lib/sgsi\n"
        "sudo chmod 750 /var/lib/sgsi /etc/sgsi\n"
        "sudo chmod 755 /opt/sgsi",
        "Creación del usuario de servicio y directorios",
    )
    m.table(
        ["Ruta", "Contenido", "Permisos"],
        [
            ["`/opt/sgsi`", "Código fuente del repositorio.", "`sgsi:sgsi`, 755."],
            ["`/var/lib/sgsi`", "Evidencias, adjuntos y datos persistentes.", "`sgsi:sgsi`, 750."],
            ["`/var/lib/sgsi/evidencias`", "Evidencias de controles y carpeta `tickets/`.", "`sgsi:sgsi`, 750."],
            ["`/etc/sgsi/sgsi.env`", "Variables de entorno y secretos.", "`root:sgsi`, 640."],
        ],
        [5.0, 6.6, 4.8],
        caption="Directorios del despliegue",
    )
    m.h2("Instalar el código fuente")
    m.p("Clone el repositorio en `/opt/sgsi` con el usuario de servicio y ubique la versión aprobada.")
    m.code(
        "sudo -u sgsi git clone <URL_DEL_REPOSITORIO> /opt/sgsi\n"
        "cd /opt/sgsi\n"
        "sudo -u sgsi git checkout <TAG_O_COMMIT_APROBADO>\n"
        "ls -la /opt/sgsi/sgsi",
        "Obtención del código en producción",
    )
    m.p(
        "Si el servidor no tiene acceso al repositorio, genere un artefacto (ZIP o tar) desde el "
        "ambiente de desarrollo, cópielo por un canal seguro y descomprímalo en `/opt/sgsi` "
        "respetando el usuario `sgsi`."
    )
    m.h2("Instalar Python y dependencias")
    m.code(
        "sudo -u sgsi python3 -m venv /opt/sgsi/sgsi/backend/.venv\n"
        "sudo -u sgsi /opt/sgsi/sgsi/backend/.venv/bin/pip install --upgrade pip\n"
        "sudo -u sgsi /opt/sgsi/sgsi/backend/.venv/bin/pip install \\\n"
        "  -r /opt/sgsi/sgsi/backend/requirements.txt \"psycopg[binary]\"",
        "Entorno virtual y dependencias de producción",
    )
    m.callout(
        "PostgreSQL requiere `psycopg`:",
        "el archivo `requirements.txt` no incluye el driver. Si omite `psycopg[binary]`, la API "
        "fallará al iniciar con un error de tipo `ModuleNotFoundError: No module named 'psycopg'`.",
        "warning",
    )
    m.h2("Crear la base de datos PostgreSQL")
    m.p("Cree el rol y la base con un usuario administrador de PostgreSQL. Reemplace `<CLAVE_DB>` por una contraseña robusta.")
    m.code(
        "sudo -u postgres psql <<'SQL'\n"
        "CREATE ROLE sgsi_app LOGIN PASSWORD '<CLAVE_DB>';\n"
        "CREATE DATABASE sgsi OWNER sgsi_app ENCODING 'UTF8';\n"
        "SQL",
        "Creación del rol y la base de datos",
    )
    m.p("Verifique la conexión por TCP con el mismo usuario que utilizará la aplicación.")
    m.code(
        "psql \"postgresql://sgsi_app:<CLAVE_DB>@127.0.0.1:5432/sgsi\" \\\n"
        "  -c \"SELECT current_database(), current_user, version();\"",
        "Verificación de la conexión a PostgreSQL",
    )
    m.p(
        "Si la base está en DB-01, habilite la escucha en la interfaz interna, autorice en "
        "`pg_hba.conf` solo la IP de APP-01 y permita el puerto 5432 en el firewall interno. No "
        "exponga PostgreSQL a la red de usuarios ni a Internet."
    )
    m.p(
        "Cree un archivo `.pgpass` para el usuario `sgsi`, de modo que los respaldos y las "
        "restauraciones no soliciten la contraseña ni la expongan en la línea de comandos. Use una "
        "contraseña alfanumérica para evitar problemas de escape en el archivo."
    )
    m.code(
        'sudo -u sgsi bash -c \'umask 077; printf "127.0.0.1:5432:sgsi:sgsi_app:%s\\n" '
        '"<CLAVE_DB>" > /home/sgsi/.pgpass\'\n'
        'sudo -u sgsi chmod 600 /home/sgsi/.pgpass\n'
        'sudo -u sgsi env PGPASSFILE=/home/sgsi/.pgpass \\\n'
        '  psql -h 127.0.0.1 -U sgsi_app -d sgsi -c "SELECT current_user;"',
        "Configuración de .pgpass para respaldos",
    )
    m.h2("Configurar variables de entorno")
    m.p(
        "Cree `/etc/sgsi/sgsi.env` con las variables de la aplicación. Genere la clave JWT con "
        "`openssl rand -hex 32` y no reutilice la clave de desarrollo."
    )
    m.code(
        "openssl rand -hex 32",
        "Generación de la clave secreta para JWT",
    )
    m.code(
        "SGSI_DATABASE_URL=postgresql+psycopg://sgsi_app:<CLAVE_DB>@127.0.0.1:5432/sgsi\n"
        "SGSI_SECRET_KEY=<CLAVE_JWT_DE_64_HEX>\n"
        "SGSI_TOKEN_EXPIRE=480\n"
        "SGSI_DATA_DIR=/var/lib/sgsi\n"
        "SGSI_UPLOAD_DIR=/var/lib/sgsi/evidencias\n"
        "SGSI_APP_URL=https://<DOMINIO>\n"
        "SGSI_SMTP_HOST=<HOST_SMTP>\n"
        "SGSI_SMTP_PORT=587\n"
        "SGSI_SMTP_USER=<USUARIO_SMTP>\n"
        "SGSI_SMTP_PASSWORD=<CLAVE_SMTP>\n"
        "SGSI_SMTP_FROM=sgsi@<DOMINIO_INSTITUCIONAL>\n"
        "SGSI_SMTP_TO=ciberseguridad@<DOMINIO_INSTITUCIONAL>\n"
        "SGSI_SMTP_STARTTLS=1\n"
        "SGSI_PUBLIC_RATE_LIMIT=5/600\n"
        "SGSI_PUBLIC_LOOKUP_RATE_LIMIT=30/600\n"
        "SGSI_TRUST_PROXY=1",
        "Contenido de /etc/sgsi/sgsi.env",
    )
    m.code(
        "sudo chown root:sgsi /etc/sgsi/sgsi.env\n"
        "sudo chmod 640 /etc/sgsi/sgsi.env",
        "Protección del archivo de variables",
    )
    m.callout(
        "Contraseñas especiales en la URL:",
        "si la clave de la base contiene `@`, `:`, `/` u otros caracteres reservados, codifíquela "
        "en formato URL (por ejemplo, `@` como `%40`) o utilice una contraseña alfanumérica larga. "
        "Una URL mal formada es una causa frecuente de fallo de conexión.",
        "info",
    )
    m.p(
        "No incluya `/etc/sgsi/sgsi.env` en Git, respaldos sin cifrar ni capturas de pantalla. "
        "El archivo contiene la clave JWT y las credenciales de base de datos y SMTP."
    )
    m.h2("Inicializar el esquema y la cuenta administradora")
    m.p(
        "El esquema se crea automáticamente al iniciar la API o al ejecutar el script de "
        "administración. Use el script incluido para crear la cuenta inicial sin cargar datos de "
        "demostración."
    )
    m.code(
        "sudo -u sgsi bash -c 'set -a; . /etc/sgsi/sgsi.env; set +a; \\\n"
        "  cd /opt/sgsi/sgsi/backend && \\\n"
        "  .venv/bin/python scripts/crear_admin.py --username admin.sistema'",
        "Creación de la cuenta administradora inicial",
    )
    m.p(
        "El script solicita la contraseña de forma interactiva, exige al menos 12 caracteres y crea "
        "el rol `admin_sistema`. No carga controles, incidentes ni usuarios de demostración. Para "
        "cambiar la contraseña de una cuenta existente, agregue `--reset`."
    )
    m.code(
        "sudo -u sgsi bash -c 'set -a; . /etc/sgsi/sgsi.env; set +a; \\\n"
        "  cd /opt/sgsi/sgsi/backend && \\\n"
        "  .venv/bin/python scripts/crear_admin.py --username admin.sistema --reset'",
        "Restablecimiento de la contraseña del administrador",
    )
    m.p("Verifique que las tablas se hayan creado correctamente.")
    m.code(
        "sudo -u postgres psql -d sgsi -c \"\\dt\"\n"
        "# Deben aparecer usuarios, controles, incidentes, terceros, persona_controles,\n"
        "# tickets, ticket_adjuntos, notificaciones y auditoria_usuarios, entre otras.",
        "Verificación del esquema",
    )
    m.callout(
        "Si la base ya existía:",
        "`create_all` crea las tablas faltantes, pero no modifica columnas ni tipos existentes. Si "
        "actualiza desde una versión anterior, revise las notas de versión y prueba la migración en "
        "staging antes de aplicarla en producción.",
        "warning",
    )
    m.h2("Compilar el frontend")
    m.code(
        "cd /opt/sgsi/sgsi/frontend\n"
        "sudo -u sgsi npm ci\n"
        "sudo -u sgsi npm run build\n"
        "ls -la dist",
        "Compilación de la SPA",
    )
    m.p(
        "`npm ci` instala exactamente las versiones del `package-lock.json`. Si el artefacto no "
        "incluye el lockfile, use `npm install`. El resultado queda en `frontend/dist` y Nginx lo "
        "publica como sitio estático."
    )
    m.code(
        "sudo chmod -R a+rX /opt/sgsi/sgsi/frontend/dist\n"
        "sudo chmod 755 /opt/sgsi /opt/sgsi/sgsi /opt/sgsi/sgsi/frontend",
        "Permisos de lectura para Nginx",
    )
    m.h2("Configurar el servicio systemd")
    m.p("Cree la unidad que mantiene la API activa y la reinicia si falla.")
    m.code(
        "[Unit]\n"
        "Description=SGSI API (FastAPI)\n"
        "After=network-online.target postgresql.service\n"
        "Wants=network-online.target\n"
        "\n"
        "[Service]\n"
        "Type=simple\n"
        "User=sgsi\n"
        "Group=sgsi\n"
        "WorkingDirectory=/opt/sgsi/sgsi/backend\n"
        "EnvironmentFile=/etc/sgsi/sgsi.env\n"
        "Environment=PYTHONDONTWRITEBYTECODE=1\n"
        "Environment=PYTHONUNBUFFERED=1\n"
        "ExecStart=/opt/sgsi/sgsi/backend/.venv/bin/uvicorn app.main:app \\\n"
        "  --host 127.0.0.1 --port 8000 --workers 1 \\\n"
        "  --proxy-headers --forwarded-allow-ips=127.0.0.1\n"
        "Restart=on-failure\n"
        "RestartSec=5\n"
        "TimeoutStopSec=30\n"
        "UMask=0077\n"
        "NoNewPrivileges=true\n"
        "PrivateTmp=true\n"
        "ProtectSystem=full\n"
        "ProtectHome=true\n"
        "ReadWritePaths=/var/lib/sgsi\n"
        "\n"
        "[Install]\n"
        "WantedBy=multi-user.target",
        "/etc/systemd/system/sgsi.service",
    )
    m.code(
        "sudo systemctl daemon-reload\n"
        "sudo systemctl enable --now sgsi\n"
        "sudo systemctl status sgsi --no-pager\n"
        "curl -fsS http://127.0.0.1:8000/api/health",
        "Habilitación y verificación del servicio",
    )
    m.p("Si el servicio falla, revise los logs con `sudo journalctl -u sgsi -n 100 --no-pager`.")
    m.callout(
        "Un solo worker:",
        "el límite de solicitudes públicas se mantiene en memoria por proceso. Con `--workers 1` el "
        "límite es consistente. Si necesita más capacidad, escale horizontalmente y complemente con "
        "el límite de Nginx; con varios workers, el límite efectivo se multiplica.",
        "info",
    )
    m.h2("Configurar Nginx")
    m.p(
        "Cree el sitio de Nginx. La configuración publica la SPA, redirige `/api` a Uvicorn y aplica "
        "un límite adicional al envío público de tickets."
    )
    m.code(
        "limit_req_zone $binary_remote_addr zone=sgsi_public:10m rate=6r/m;\n"
        "\n"
        "server {\n"
        "    listen 80;\n"
        "    server_name <DOMINIO>;\n"
        "\n"
        "    root /opt/sgsi/sgsi/frontend/dist;\n"
        "    index index.html;\n"
        "    client_max_body_size 60m;\n"
        "\n"
        "    add_header X-Content-Type-Options nosniff always;\n"
        "    add_header X-Frame-Options DENY always;\n"
        "    add_header Referrer-Policy strict-origin-when-cross-origin always;\n"
        "\n"
        "    location = /api/public/tickets {\n"
        "        access_log off;\n"
        "        limit_req zone=sgsi_public burst=3 nodelay;\n"
        "        proxy_pass http://127.0.0.1:8000;\n"
        "        proxy_set_header Host $host;\n"
        "        proxy_set_header X-Real-IP $remote_addr;\n"
        "        proxy_set_header X-Forwarded-For $remote_addr;\n"
        "        proxy_set_header X-Forwarded-Proto $scheme;\n"
        "        proxy_read_timeout 60s;\n"
        "    }\n"
        "\n"
        "    location /api/public/ {\n"
        "        access_log off;\n"
        "        proxy_pass http://127.0.0.1:8000;\n"
        "        proxy_set_header Host $host;\n"
        "        proxy_set_header X-Real-IP $remote_addr;\n"
        "        proxy_set_header X-Forwarded-For $remote_addr;\n"
        "        proxy_set_header X-Forwarded-Proto $scheme;\n"
        "    }\n"
        "\n"
        "    location /api/ {\n"
        "        proxy_pass http://127.0.0.1:8000;\n"
        "        proxy_http_version 1.1;\n"
        "        proxy_set_header Host $host;\n"
        "        proxy_set_header X-Real-IP $remote_addr;\n"
        "        proxy_set_header X-Forwarded-For $remote_addr;\n"
        "        proxy_set_header X-Forwarded-Proto $scheme;\n"
        "        proxy_read_timeout 120s;\n"
        "    }\n"
        "\n"
        "    location / {\n"
        "        try_files $uri $uri/ /index.html;\n"
        "    }\n"
        "}",
        "/etc/nginx/sites-available/sgsi",
    )
    m.code(
        "sudo ln -s /etc/nginx/sites-available/sgsi /etc/nginx/sites-enabled/sgsi\n"
        "sudo rm -f /etc/nginx/sites-enabled/default\n"
        "sudo nginx -t\n"
        "sudo systemctl reload nginx",
        "Habilitación del sitio",
    )
    m.p(
        "Ajuste `rate=6r/m` y `burst=3` según la política del hospital. El backend mantiene además "
        "su propio límite (`SGSI_PUBLIC_RATE_LIMIT`), por lo que ambos se complementan."
    )
    m.p(
        "Las rutas `/api/public/` usan `access_log off` para no almacenar la IP del emisor en el "
        "log de acceso de Nginx. El límite de tasa sigue operando en Nginx y en la aplicación. Si "
        "el hospital exige conservar logs para diagnóstico, use un destino con retención mínima y "
        "acceso restringido, y documente el tratamiento en la política de privacidad."
    )
    m.callout(
        "Cabecera X-Forwarded-For:",
        "Nginx debe sobrescribir la cabecera con `$remote_addr`, no reenviar el valor del cliente. "
        "De lo contrario, un emisor podría falsificar su IP y evadir el límite de tasa. Mantenga "
        "`SGSI_TRUST_PROXY=1` solo si Nginx es el único proxy de confianza.",
        "warning",
    )
    m.h2("Habilitar HTTPS")
    m.p(
        "El SGSI debe publicarse por HTTPS. Elija una de las dos opciones según el certificado "
        "disponible en el hospital."
    )
    m.h3("Opción A: certificado institucional")
    m.p(
        "Copie el certificado y la llave emitidos por la CA institucional en rutas protegidas, por "
        "ejemplo `/etc/ssl/certs/sgsi.crt` y `/etc/ssl/private/sgsi.key`, y modifique el bloque "
        "`server` para escuchar en 443."
    )
    m.code(
        "server {\n"
        "    listen 443 ssl http2;\n"
        "    server_name <DOMINIO>;\n"
        "\n"
        "    ssl_certificate     /etc/ssl/certs/sgsi.crt;\n"
        "    ssl_certificate_key /etc/ssl/private/sgsi.key;\n"
        "    ssl_protocols TLSv1.2 TLSv1.3;\n"
        "    ssl_session_cache shared:SSL:10m;\n"
        "\n"
        "    # ... resto de la configuración del sitio ...\n"
        "}\n"
        "\n"
        "server {\n"
        "    listen 80;\n"
        "    server_name <DOMINIO>;\n"
        "    return 301 https://$host$request_uri;\n"
        "}",
        "Bloque HTTPS con certificado institucional",
    )
    m.h3("Opción B: Let's Encrypt")
    m.p(
        "Para un nombre público y con el puerto 80 accesible, instale Certbot y solicite el "
        "certificado. El plugin de Nginx ajusta el bloque automáticamente."
    )
    m.code(
        "sudo apt install -y certbot python3-certbot-nginx\n"
        "sudo certbot --nginx -d <DOMINIO>\n"
        "sudo systemctl status certbot.timer --no-pager",
        "Emisión y renovación automática del certificado",
    )
    m.p(
        "Agregue `add_header Strict-Transport-Security \"max-age=31536000\" always;` solo después de "
        "confirmar que HTTPS funciona correctamente. Verifique la renovación con "
        "`sudo certbot renew --dry-run`."
    )
    m.code(
        "curl -I https://<DOMINIO>/\n"
        "curl -fsS https://<DOMINIO>/api/health\n"
        "openssl s_client -connect <DOMINIO>:443 -servername <DOMINIO> </dev/null 2>/dev/null | openssl x509 -noout -dates",
        "Verificación de HTTPS",
    )
    m.h2("Configurar el firewall")
    m.p("Habilite solo los puertos necesarios. Permita SSH antes de activar UFW para no perder el acceso.")
    m.code(
        "sudo ufw default deny incoming\n"
        "sudo ufw default allow outgoing\n"
        "sudo ufw allow OpenSSH\n"
        "sudo ufw allow 443/tcp\n"
        "sudo ufw allow 80/tcp\n"
        "sudo ufw enable\n"
        "sudo ufw status verbose",
        "Configuración del firewall",
    )
    m.bullets([
        "El puerto 8000 no se publica: Uvicorn escucha solo en `127.0.0.1`.",
        "El puerto 5432 no se abre en APP-01; si la base está en DB-01, permita 5432 solo desde la IP de APP-01.",
        "El puerto 80 puede cerrarse después de la emisión del certificado si no se usa para redirección.",
        "La salida al relay SMTP (587/465) debe estar permitida en el firewall perimetral.",
    ])
    m.h2("Configurar notificaciones por correo")
    m.p(
        "Complete las variables `SGSI_SMTP_*` en `/etc/sgsi/sgsi.env`, reinicie el servicio y realice "
        "una prueba. El correo solo incluye código, tipo, severidad y enlace a la bandeja; nunca el "
        "contenido del ticket ni los adjuntos."
    )
    m.code(
        "sudo systemctl restart sgsi\n"
        "sudo journalctl -u sgsi -n 50 --no-pager | grep -i smtp",
        "Reinicio y revisión de logs de correo",
    )
    m.steps([
        "Ingrese a `/reportar` y envíe un reporte de prueba con el medio **Correo electrónico** seleccionado.",
        "Verifique la recepción en los buzones configurados en `SGSI_SMTP_TO`.",
        "Ingrese como encargado y confirme que el ticket aparece en la Ticketera.",
        "Si el correo no llega, revise la bandeja interna, los logs y la configuración del relay. El ticket debe haberse creado igualmente.",
    ])
    m.callout(
        "Un fallo de SMTP no bloquea el ticket:",
        "el envío es asíncrono y se registra en el log. Si el correo es crítico para la operación, "
        "configure monitoreo del relay y de la cola de notificaciones.",
        "info",
    )
    m.h2("Verificación integral")
    m.p("Ejecute la siguiente lista después de completar la configuración. Registre el resultado y la fecha.")
    m.table(
        ["#", "Verificación", "Comando o acción", "Resultado esperado"],
        [
            ["1", "Servicio activo", "`systemctl is-active sgsi`", "`active`"],
            ["2", "Salud de la API", "`curl -fsS http://127.0.0.1:8000/api/health`", "`{\"status\":\"ok\"}`"],
            ["3", "Sitio publicado", "`curl -I https://<DOMINIO>/`", "HTTP 200 y cabecera HSTS si aplica."],
            ["4", "SPA en rutas internas", "Abrir `https://<DOMINIO>/reportar` y recargar", "La ruta responde sin 404."],
            ["5", "API a través de Nginx", "`curl -fsS https://<DOMINIO>/api/health`", "`{\"status\":\"ok\"}`"],
            ["6", "Login administrador", "Ingresar con `admin.sistema`", "Acceso al módulo Usuarios."],
            ["7", "Creación de usuario", "Crear un usuario de prueba y luego deshabilitarlo", "El usuario aparece en la lista."],
            ["8", "Login de negocio", "Ingresar con un usuario encargado", "Acceso a Ticketera y módulos."],
            ["9", "Formulario público", "Enviar un reporte de prueba", "Entrega código y código de seguimiento."],
            ["10", "Seguimiento", "Consultar el código privado", "Muestra estado y fechas."],
            ["11", "Ticketera", "Abrir el ticket de prueba como encargado", "Visible con su severidad y categoría."],
            ["12", "Correo", "Revisar el buzón configurado", "Notificación recibida (si SMTP está activo)."],
            ["13", "Evidencias", "Subir y descargar un archivo en un control", "Archivo íntegro y descargable."],
            ["14", "Respaldos", "Ejecutar el respaldo manual", "Archivos creados y no vacíos."],
        ],
        [0.8, 4.2, 6.4, 5.0],
        caption="Checklist de verificación integral",
        align_center_cols=[0],
    )
    m.h2("Puesta en marcha y primeras tareas")
    m.p("Con la instalación verificada, complete las siguientes tareas antes de habilitar el acceso a los usuarios.")
    m.steps([
        "Cree las cuentas reales de los cinco roles y entregue las credenciales por un canal seguro.",
        "Cargue el catálogo de controles ISO/IEC 27001 y asigne responsables (ver sección 5.15.1).",
        "Configure los destinatarios de correo y valide la recepción con el equipo de ciberseguridad.",
        "Programe los respaldos y verifique la restauración en un ambiente de pruebas.",
        "Configure el monitoreo de disponibilidad, disco y logs.",
        "Capacite a los usuarios con el Manual de Usuario y difunda el canal `/reportar`.",
        "Registre la línea base: versión, fecha, responsables y configuración aplicada.",
    ])
    m.h3("Carga inicial del catálogo de controles")
    m.p(
        "Una instalación nueva no incluye controles. El sistema no dispone de importación masiva de "
        "controles, por lo que existen dos alternativas:"
    )
    m.bullets([
        "**Carga manual:** el encargado crea los controles del Anexo A desde el módulo Controles, siguiendo el Manual de Usuario. Es la opción recomendada para producción.",
        "**Carga desde datos de demostración:** en un ambiente de piloto se puede ejecutar `python -m app.seed` para obtener los 20 controles de ejemplo y luego depurar incidentes, terceros, personas y tickets de demostración. No use este método si ya existen datos reales.",
    ])
    m.callout(
        "Los datos de demostración no son datos institucionales:",
        "antes de la operación real, elimine o reemplace los incidentes, proveedores, personas y "
        "tickets de ejemplo, y deshabilite las cuentas demo. La contraseña `demo123` nunca debe "
        "quedar activa en producción.",
        "warning",
    )

    # ------------------------------------------------------------------ 6
    m.h1("Configuración de la aplicación")
    m.h2("Variables de entorno")
    m.table(
        ["Variable", "Por defecto", "Obligatoria en producción", "Descripción"],
        [
            ["`SGSI_DATABASE_URL`", "`sqlite:///data/sgsi.db`", "Sí", "Cadena SQLAlchemy; use `postgresql+psycopg://...`."],
            ["`SGSI_SECRET_KEY`", "Clave de desarrollo", "Sí", "Firma de los tokens JWT; cámbiela y protéjala."],
            ["`SGSI_TOKEN_EXPIRE`", "`480`", "No", "Vigencia del token en minutos."],
            ["`SGSI_DATA_DIR`", "`backend/data`", "Sí", "Carpeta de datos; en producción `/var/lib/sgsi`."],
            ["`SGSI_UPLOAD_DIR`", "`backend/data/evidencias`", "Sí", "Carpeta base de evidencias y adjuntos."],
            ["`SGSI_APP_URL`", "`http://localhost:5173`", "Sí", "URL base de los enlaces en las notificaciones."],
            ["`SGSI_SMTP_HOST`", "Vacío (simulado)", "No", "Host del relay SMTP."],
            ["`SGSI_SMTP_PORT`", "`587`", "No", "Puerto SMTP; 587 con STARTTLS o 465 con SSL."],
            ["`SGSI_SMTP_USER`", "Vacío", "No", "Usuario SMTP."],
            ["`SGSI_SMTP_PASSWORD`", "Vacío", "No", "Contraseña SMTP."],
            ["`SGSI_SMTP_FROM`", "`sgsi@hospital.local`", "No", "Remitente de las notificaciones."],
            ["`SGSI_SMTP_TO`", "Vacío", "No", "Destinatarios separados por coma."],
            ["`SGSI_SMTP_STARTTLS`", "`1`", "No", "Activa STARTTLS en el puerto 587."],
            ["`SGSI_PUBLIC_RATE_LIMIT`", "`5/600`", "No", "Envíos públicos por cliente cada 600 segundos."],
            ["`SGSI_PUBLIC_LOOKUP_RATE_LIMIT`", "`30/600`", "No", "Consultas de seguimiento por cliente."],
            ["`SGSI_TRUST_PROXY`", "`0`", "Sí, detrás de Nginx", "Usa `X-Forwarded-For` para identificar al cliente."],
        ],
        [5.9, 4.0, 2.5, 4.0],
        caption="Variables de entorno del SGSI",
        font_size=8.3,
    )
    m.h2("Base de datos y ruta de datos")
    m.p(
        "En producción, `SGSI_DATABASE_URL` debe apuntar a PostgreSQL y `SGSI_DATA_DIR` a una ruta "
        "absoluta con permisos restringidos. La base SQLite solo se usa en desarrollo."
    )
    m.bullets([
        "La API crea las tablas faltantes al iniciar (`create_all`), pero no ejecuta migraciones.",
        "Los archivos de evidencia y adjuntos se guardan bajo `SGSI_UPLOAD_DIR`; los tickets en `tickets/<código>/`.",
        "No comparta el directorio de datos entre ambientes ni lo incluya en el repositorio.",
        "Si cambia `SGSI_DATA_DIR`, mueva también los archivos existentes y actualice los permisos.",
    ])
    m.h2("Límite de solicitudes")
    m.p(
        "El límite público se aplica en memoria por proceso y por cliente. La IP no se persiste: se "
        "usa un hash con sal en memoria. Nginx agrega un límite complementario."
    )
    m.bullets([
        "`SGSI_PUBLIC_RATE_LIMIT=5/600`: máximo 5 envíos cada 10 minutos por cliente.",
        "`SGSI_PUBLIC_LOOKUP_RATE_LIMIT=30/600`: máximo 30 consultas de seguimiento cada 10 minutos.",
        "Con `SGSI_TRUST_PROXY=1`, la API usa `X-Forwarded-For`; Nginx debe sobrescribirla con `$remote_addr`.",
        "Con más de un worker, cada proceso mantiene su propio contador. Para un límite estricto, use un worker o refuerce Nginx.",
    ])
    m.h2("Notificaciones")
    m.p(
        "Si `SGSI_SMTP_HOST` está vacío, el envío se simula y queda registrado en el log. La bandeja "
        "interna se crea para los encargados activos cuando el emisor la selecciona."
    )
    m.bullets([
        "El correo incluye código, tipo, severidad y enlace; no incluye descripción ni adjuntos.",
        "Un fallo de SMTP no revierte la creación del ticket.",
        "Los destinatarios se configuran en `SGSI_SMTP_TO`, separados por coma.",
        "Use una cuenta de servicio y no una cuenta personal para el envío.",
    ])
    m.h2("Almacenamiento de evidencias y adjuntos")
    m.p(
        "Las evidencias de controles se guardan en `SGSI_UPLOAD_DIR` y los adjuntos de tickets en "
        "`SGSI_UPLOAD_DIR/tickets/<código>/`. Los archivos se sirven solo mediante la API autenticada, "
        "no directamente por Nginx."
    )
    m.table(
        ["Límite", "Valor", "Aplica a"],
        [
            ["Archivos por ticket", "5", "Formulario público y API."],
            ["Tamaño por archivo", "10 MB", "Adjuntos de tickets."],
            ["Extensiones permitidas", "PDF, PNG, JPG/JPEG, TXT, EML, MSG, DOCX, XLSX, CSV", "Adjuntos de tickets."],
            ["Cuerpo máximo de Nginx", "60 MB", "Solicitudes multipart; incluye evidencias."],
        ],
        [4.6, 7.0, 4.8],
        caption="Límites de archivos",
    )
    m.p(
        "Verifique periódicamente el espacio libre y la antigüedad de los archivos. La aplicación no "
        "elimina evidencias ni adjuntos automáticamente; la retención debe definirse con el hospital."
    )
    m.h2("Registro y monitoreo")
    m.bullets([
        "API: `sudo journalctl -u sgsi -f`.",
        "Nginx: `/var/log/nginx/access.log` y `/var/log/nginx/error.log`.",
        "Salud: `GET /api/health`; úselo en el monitoreo de disponibilidad.",
        "La API no escribe las rutas públicas en su log de acceso y Nginx usa `access_log off` en `/api/public/`.",
        "Configure alertas para servicio caído, errores 5xx, disco bajo y fallos de respaldo.",
        "No registre tokens, contraseñas ni contenido de tickets en logs propios.",
    ])
    m.h2("Workers y escalamiento")
    m.p(
        "La configuración recomendada es un worker de Uvicorn detrás de Nginx. La API es sin estado "
        "(JWT), por lo que puede escalar horizontalmente, pero debe considerar:"
    )
    m.bullets([
        "El límite de tasa en memoria es por proceso; con N workers el límite efectivo se multiplica.",
        "SQLite no es adecuado para múltiples procesos o nodos; use PostgreSQL.",
        "Si usa varios servidores de aplicación, comparta el almacenamiento de evidencias y adjuntos o use un volumen común.",
        "Mantenga `SGSI_SECRET_KEY` idéntica en todos los nodos para validar los tokens.",
        "Configure `client_max_body_size` y tiempos de espera de Nginx de forma consistente.",
    ])

    # ------------------------------------------------------------------ 7
    m.h1("Operación y mantenimiento")
    m.h2("Operación diaria")
    m.checklist([
        "Verificar el estado del servicio y la salud de la API.",
        "Revisar el espacio libre en `/var/lib/sgsi` y en la base de datos.",
        "Revisar los logs de la API y de Nginx en busca de errores repetidos.",
        "Confirmar que el respaldo de la noche anterior se generó correctamente.",
        "Revisar la Ticketera y las notificaciones pendientes (encargado).",
    ])
    m.h2("Respaldos")
    m.p(
        "El respaldo debe incluir la base de datos, los archivos de evidencias y adjuntos, y la "
        "configuración (sin secretos en texto plano). Programe una tarea diaria y verifique el "
        "resultado."
    )
    m.code(
        "sudo install -d -o sgsi -g sgsi -m 750 /var/backups/sgsi\n"
        "sudo -u sgsi env PGPASSFILE=/home/sgsi/.pgpass \\\n"
        "  pg_dump -h 127.0.0.1 -U sgsi_app -Fc -d sgsi \\\n"
        "  -f /var/backups/sgsi/sgsi_$(date +%F).dump\n"
        "sudo tar -czf /var/backups/sgsi/archivos_$(date +%F).tar.gz \\\n"
        "  -C /var/lib/sgsi evidencias",
        "Respaldo manual de base de datos y archivos",
    )
    m.p(
        "Copie los respaldos a BK-01 o al almacenamiento institucional, con retención definida "
        "(por ejemplo, 30 diarios y 12 mensuales). Cifre los respaldos que salgan del servidor y "
        "proteja la clave de cifrado en un gestor de secretos."
    )
    m.code(
        "15 2 * * * /usr/bin/sudo -u sgsi env PGPASSFILE=/home/sgsi/.pgpass /usr/bin/pg_dump -h 127.0.0.1 -U sgsi_app -Fc -d sgsi -f /var/backups/sgsi/sgsi_$(date +\\%F).dump",
        "Ejemplo de tarea cron (ajuste la ruta y el usuario)",
    )
    m.callout(
        "Un respaldo no verificado no es un respaldo:",
        "pruebe la restauración al menos una vez al trimestre en un ambiente de staging y registre "
        "el resultado. Verifique el tamaño y la fecha de los archivos generados.",
        "warning",
    )
    m.h2("Restauración")
    m.p("Ante una pérdida de datos, detenga el servicio y restaure en el orden correcto.")
    m.steps([
        "Detenga la API: `sudo systemctl stop sgsi`.",
        "Genere un respaldo del estado actual antes de sobrescribir.",
        "Restaure la base de datos con `pg_restore` sobre una base existente o recreada.",
        "Restaure la carpeta de evidencias y adjuntos y ajuste los permisos a `sgsi:sgsi`.",
        "Inicie el servicio y valide login, tickets, evidencias y reportes.",
        "Registre el incidente, la causa, el respaldo utilizado y el tiempo de recuperación.",
    ])
    m.code(
        "sudo systemctl stop sgsi\n"
        "sudo -u postgres dropdb --if-exists sgsi\n"
        "sudo -u postgres createdb -O sgsi_app -E UTF8 sgsi\n"
        "sudo -u sgsi env PGPASSFILE=/home/sgsi/.pgpass \\\n"
        "  pg_restore -h 127.0.0.1 -U sgsi_app -d sgsi \\\n"
        "  /var/backups/sgsi/sgsi_2026-12-04.dump\n"
        "sudo tar -xzf /var/backups/sgsi/archivos_2026-12-04.tar.gz -C /var/lib/sgsi\n"
        "sudo chown -R sgsi:sgsi /var/lib/sgsi\n"
        "sudo systemctl start sgsi\n"
        "curl -fsS http://127.0.0.1:8000/api/health",
        "Restauración de base de datos y archivos",
    )
    m.p(
        "Ajuste el nombre de los archivos a la fecha real. Si la base está en DB-01, ejecute "
        "`pg_restore` en ese servidor o con la cadena de conexión correspondiente. Valide la "
        "consistencia de los adjuntos: un ticket puede referenciar un archivo que no se restauró."
    )
    m.h2("Actualización de versión")
    m.p("Planifique la actualización en una ventana de mantenimiento y respalde antes de cambiar el código.")
    m.steps([
        "Ejecute un respaldo completo y verifique que sea restaurable.",
        "Detenga el servicio y registre la versión actual (tag o commit).",
        "Obtenga la nueva versión del código aprobado.",
        "Actualice dependencias del backend e instale el driver de PostgreSQL si corresponde.",
        "Recompile el frontend y publique el nuevo `dist`.",
        "Inicie el servicio, revise los logs y ejecute el checklist de verificación.",
        "Si falla, aplique el plan de reversión.",
    ])
    m.code(
        "cd /opt/sgsi\n"
        "sudo -u sgsi git fetch --tags\n"
        "sudo -u sgsi git checkout <NUEVO_TAG>\n"
        "sudo -u sgsi /opt/sgsi/sgsi/backend/.venv/bin/pip install \\\n"
        "  -r /opt/sgsi/sgsi/backend/requirements.txt \"psycopg[binary]\"\n"
        "cd /opt/sgsi/sgsi/frontend\n"
        "sudo -u sgsi npm ci\n"
        "sudo -u sgsi npm run build\n"
        "sudo chmod -R a+rX /opt/sgsi/sgsi/frontend/dist\n"
        "sudo systemctl restart sgsi\n"
        "sudo journalctl -u sgsi -n 50 --no-pager",
        "Actualización del código y dependencias",
    )
    m.callout(
        "Cambios de esquema:",
        "el proyecto no incluye migraciones automáticas. Si la nueva versión agrega o modifica "
        "columnas, solicite el script de migración al equipo de desarrollo y pruébelo en staging. "
        "`create_all` no altera tablas existentes.",
        "warning",
    )
    m.h2("Reversión")
    m.p(
        "Si la nueva versión no supera la verificación, vuelva al tag anterior y restaure la base de "
        "datos solo si el esquema cambió. Conserve una copia del `dist` anterior para revertir el "
        "frontend sin recompilar."
    )
    m.code(
        "cd /opt/sgsi\n"
        "sudo -u sgsi git checkout <TAG_ANTERIOR>\n"
        "sudo systemctl restart sgsi\n"
        "# Si el esquema cambió, restaure el respaldo previo a la actualización.",
        "Reversión de código",
    )
    m.h2("Rotación de credenciales")
    m.bullets([
        "**Clave JWT (`SGSI_SECRET_KEY`):** al cambiarla se invalidan todas las sesiones; coordine la rotación y comunique a los usuarios.",
        "**Contraseña de base de datos:** cámbiela en PostgreSQL y en `/etc/sgsi/sgsi.env`, luego reinicie el servicio.",
        "**Contraseña SMTP:** actualícela en el archivo de entorno y reinicie; verifique una notificación.",
        "**Administrador del SGSI:** use `scripts/crear_admin.py --reset` y entregue la nueva clave por un canal seguro.",
        "Registre cada rotación en la bitácora de cambios y actualice el gestor de secretos.",
    ])

    # ------------------------------------------------------------------ 8
    m.h1("Solución de problemas")
    m.p(
        "Antes de escalar, revise el estado del servicio, los logs y la configuración. La siguiente "
        "tabla resume los fallos más frecuentes durante la instalación y la operación."
    )
    m.table(
        ["Síntoma", "Causa probable", "Acción recomendada"],
        [
            ["`502 Bad Gateway` en Nginx", "Uvicorn no está activo o no escucha en 8000.", "`systemctl status sgsi`, `journalctl -u sgsi -n 100` y `curl 127.0.0.1:8000/api/health`."],
            ["`404` al recargar una ruta interna", "Falta la regla SPA en Nginx.", "Verifique `try_files $uri $uri/ /index.html;`."],
            ["`ModuleNotFoundError: psycopg`", "Falta el driver de PostgreSQL.", "Instale `\"psycopg[binary]\"` en el venv y reinicie."],
            ["Error de autenticación de BD", "Clave incorrecta, URL mal codificada o `pg_hba.conf`.", "Pruebe con `psql`, revise la URL y la regla de autenticación."],
            ["`Address already in use`", "Otro proceso ocupa el puerto 8000.", "`ss -ltnp | grep 8000` y detenga el proceso o cambie el puerto."],
            ["`413 Request Entity Too Large`", "El archivo supera `client_max_body_size`.", "Ajuste Nginx y reinicie; recuerde el límite de 10 MB por adjunto."],
            ["No se pueden subir evidencias", "Permisos de `/var/lib/sgsi`.", "`chown -R sgsi:sgsi /var/lib/sgsi` y `chmod 750`."],
            ["El formulario público responde 429", "Límite de tasa alcanzado.", "Espere el periodo o ajuste `SGSI_PUBLIC_RATE_LIMIT` y Nginx."],
            ["Todos los clientes comparten el límite", "`SGSI_TRUST_PROXY` mal configurado o XFF no sobrescrita.", "Active `SGSI_TRUST_PROXY=1` y use `proxy_set_header X-Forwarded-For $remote_addr;`."],
            ["No llegan correos", "SMTP no configurado, credenciales o firewall.", "Revise variables, logs, relay y reglas de salida; la bandeja interna debe funcionar."],
            ["Las sesiones se cierran solas", "Token vencido o `SGSI_SECRET_KEY` cambió.", "Ajuste `SGSI_TOKEN_EXPIRE` o coordine la rotación de la clave."],
            ["La página queda en blanco", "Assets no encontrados o `dist` incompleto.", "Verifique `npm run build`, permisos y la consola del navegador."],
            ["`database is locked`", "SQLite con concurrencia.", "Migre a PostgreSQL para producción."],
            ["Los plazos no coinciden", "Zona horaria o NTP incorrectos.", "Configure `America/Santiago` y sincronice la hora."],
        ],
        [5.0, 5.2, 6.2],
        caption="Errores frecuentes de instalación y operación",
    )
    m.h2("Recolección de evidencia para soporte")
    m.p("Si el problema persiste, adjunte la siguiente información al reporte:")
    m.bullets([
        "Fecha y hora del incidente, con zona horaria.",
        "Salida de `systemctl status sgsi --no-pager` y las últimas 100 líneas de `journalctl`.",
        "Entradas relevantes de `/var/log/nginx/error.log`.",
        "Versión del sistema, Python, Node.js, PostgreSQL y Nginx.",
        "Variables de entorno aplicadas, **sin** mostrar secretos.",
        "Pasos para reproducir el problema y resultado esperado.",
    ])
    m.callout(
        "Nunca envíe datos sensibles:",
        "no comparta por correo la clave JWT, las contraseñas de base de datos o SMTP, ni el archivo "
        "`/etc/sgsi/sgsi.env` sin cifrar. Oculte los valores sensibles antes de compartir capturas o logs.",
        "warning",
    )

    # ------------------------------------------------------------------ 9
    m.h1("Desinstalación")
    m.p(
        "La desinstalación elimina el servicio y, si se indica, los datos. Ejecútela solo con "
        "autorización del Encargado de Ciberseguridad y después de conservar los respaldos exigidos "
        "por la política institucional."
    )
    m.steps([
        "Genere y verifique un respaldo completo de la base de datos, evidencias y adjuntos.",
        "Detenga y deshabilite el servicio: `sudo systemctl disable --now sgsi`.",
        "Desactive el sitio de Nginx y recargue: `sudo rm /etc/nginx/sites-enabled/sgsi && sudo nginx -t && sudo systemctl reload nginx`.",
        "Elimine la unidad systemd y recargue: `sudo rm /etc/systemd/system/sgsi.service && sudo systemctl daemon-reload`.",
        "Elimine el certificado o revóquelo según el procedimiento de la CA.",
        "Elimine la base de datos y el rol de PostgreSQL solo si no se conservarán.",
        "Elimine `/opt/sgsi`, `/var/lib/sgsi` y `/etc/sgsi` solo después de confirmar los respaldos.",
        "Elimine el usuario `sgsi` si no se reutilizará.",
    ])
    m.code(
        "# Eliminación de datos (irreversible)\n"
        "sudo -u postgres dropdb --if-exists sgsi\n"
        "sudo -u postgres dropuser --if-exists sgsi_app\n"
        "sudo rm -rf /opt/sgsi /var/lib/sgsi /etc/sgsi\n"
        "sudo userdel --remove sgsi",
        "Eliminación de datos y usuario (use con extrema precaución)",
    )
    m.callout(
        "Verifique dos veces las rutas antes de ejecutar `rm -rf`:",
        "un error de tipeo puede eliminar datos de otro servicio. Confirme que `/opt/sgsi` y "
        "`/var/lib/sgsi` son los directorios de esta instalación.",
        "warning",
    )

    # ------------------------------------------------------------------ 10
    m.h1("Anexos")
    m.h2("Estructura de directorios")
    m.code(
        "/opt/sgsi/                         # Repositorio\n"
        "└── sgsi/\n"
        "    ├── backend/\n"
        "    │   ├── app/                   # API FastAPI\n"
        "    │   ├── scripts/crear_admin.py # Cuenta inicial\n"
        "    │   ├── requirements.txt\n"
        "    │   └── .venv/                 # Entorno virtual (producción)\n"
        "    └── frontend/\n"
        "        ├── src/\n"
        "        ├── public/\n"
        "        └── dist/                  # SPA compilada\n"
        "\n"
        "/var/lib/sgsi/                     # Datos persistentes\n"
        "├── evidencias/\n"
        "│   └── tickets/<código>/          # Adjuntos de tickets\n"
        "/etc/sgsi/sgsi.env                 # Variables y secretos\n"
        "/var/backups/sgsi/                 # Respaldos locales\n"
        "/etc/systemd/system/sgsi.service   # Servicio\n"
        "/etc/nginx/sites-available/sgsi    # Sitio Nginx",
        "Estructura de directorios del despliegue",
    )
    m.h2("Comandos de referencia")
    m.table(
        ["Tarea", "Comando"],
        [
            ["Estado del servicio", "`sudo systemctl status sgsi --no-pager`"],
            ["Iniciar / detener / reiniciar", "`sudo systemctl start|stop|restart sgsi`"],
            ["Logs en vivo", "`sudo journalctl -u sgsi -f`"],
            ["Salud de la API", "`curl -fsS http://127.0.0.1:8000/api/health`"],
            ["Validar Nginx", "`sudo nginx -t`"],
            ["Recargar Nginx", "`sudo systemctl reload nginx`"],
            ["Respaldo de base", "`sudo -u sgsi env PGPASSFILE=/home/sgsi/.pgpass pg_dump -h 127.0.0.1 -U sgsi_app -Fc -d sgsi -f <archivo>.dump`"],
            ["Consola PostgreSQL", "`sudo -u postgres psql -d sgsi`"],
            ["Renovar certificado", "`sudo certbot renew --dry-run`"],
            ["Espacio en disco", "`df -h /var/lib/sgsi`"],
        ],
        [5.2, 11.2],
        caption="Comandos de operación frecuentes",
    )
    m.h2("Archivo de variables completo")
    m.code(
        "SGSI_DATABASE_URL=postgresql+psycopg://sgsi_app:<CLAVE_DB>@127.0.0.1:5432/sgsi\n"
        "SGSI_SECRET_KEY=<CLAVE_JWT>\n"
        "SGSI_TOKEN_EXPIRE=480\n"
        "SGSI_DATA_DIR=/var/lib/sgsi\n"
        "SGSI_UPLOAD_DIR=/var/lib/sgsi/evidencias\n"
        "SGSI_APP_URL=https://<DOMINIO>\n"
        "SGSI_SMTP_HOST=<HOST_SMTP>\n"
        "SGSI_SMTP_PORT=587\n"
        "SGSI_SMTP_USER=<USUARIO_SMTP>\n"
        "SGSI_SMTP_PASSWORD=<CLAVE_SMTP>\n"
        "SGSI_SMTP_FROM=sgsi@<DOMINIO_INSTITUCIONAL>\n"
        "SGSI_SMTP_TO=ciberseguridad@<DOMINIO_INSTITUCIONAL>,ti@<DOMINIO_INSTITUCIONAL>\n"
        "SGSI_SMTP_STARTTLS=1\n"
        "SGSI_PUBLIC_RATE_LIMIT=5/600\n"
        "SGSI_PUBLIC_LOOKUP_RATE_LIMIT=30/600\n"
        "SGSI_TRUST_PROXY=1",
        "Plantilla de /etc/sgsi/sgsi.env",
    )
    m.h2("Unidad systemd")
    m.p("El contenido completo de la unidad se encuentra en la sección 5.9. Verifique la ruta del proyecto y del entorno virtual antes de copiarla.")
    m.h2("Configuración Nginx")
    m.p("La configuración completa del sitio y el bloque HTTPS se encuentran en las secciones 5.10 y 5.11.")
    m.h2("Script de creación de administrador")
    m.p(
        "El script `sgsi/backend/scripts/crear_admin.py` crea la cuenta inicial sin datos de "
        "demostración. Se ejecuta desde la carpeta `backend` con el entorno virtual activo."
    )
    m.code(
        "cd /opt/sgsi/sgsi/backend\n"
        "sudo -u sgsi bash -c 'set -a; . /etc/sgsi/sgsi.env; set +a; \\\n"
        "  .venv/bin/python scripts/crear_admin.py --username admin.sistema'",
        "Uso del script en producción",
    )
    m.p(
        "Opciones: `--username`, `--name`, `--reset` y `--password`. Se recomienda no usar "
        "`--password` en la línea de comandos para evitar que la clave quede en el historial; "
        "déjela para automatizaciones controladas o use la variable `SGSI_ADMIN_PASSWORD`."
    )
    m.h2("Checklist de aceptación de la instalación")
    m.checklist([
        "Servicio `sgsi` activo y habilitado al inicio.",
        "Salud de la API responde correctamente por HTTPS.",
        "SPA y rutas internas cargan sin errores 404.",
        "Login de los cinco roles validado.",
        "Creación, edición y baja lógica de usuarios verificada.",
        "Ticket público enviado, notificado y visible en la Ticketera.",
        "Consulta de seguimiento con código privado funcionando.",
        "Correo de notificación recibido (si SMTP está configurado).",
        "Carga y descarga de evidencias verificada.",
        "Reportes CSV descargados y abiertos en planilla.",
        "Respaldo manual generado y restauración probada en staging.",
        "Monitoreo de salud, disco y logs configurado.",
        "Certificado TLS vigente y renovación automática verificada.",
        "Usuarios demo deshabilitados o eliminados; contraseña `demo123` inválida.",
        "Catálogo de controles cargado y responsables asignados.",
        "Documentación y línea base entregadas al Encargado de Ciberseguridad.",
    ])
    m.h2("Glosario")
    m.table(
        ["Término", "Definición"],
        [
            ["SPA", "Aplicación web de una sola página; se ejecuta en el navegador."],
            ["API", "Interfaz de programación que expone la lógica del SGSI."],
            ["Uvicorn", "Servidor ASGI que ejecuta la aplicación FastAPI."],
            ["Systemd", "Gestor de servicios de Linux; mantiene la API activa."],
            ["Nginx", "Servidor web y proxy inverso."],
            ["PostgreSQL", "Motor de base de datos relacional de producción."],
            ["SQLite", "Base de datos en archivo, usada en desarrollo."],
            ["JWT", "Token firmado que identifica la sesión y el rol."],
            ["TLS", "Protocolo de cifrado de las comunicaciones HTTPS."],
            ["SMTP", "Protocolo de envío de correo."],
            ["Pg_dump / pg_restore", "Herramientas de respaldo y restauración de PostgreSQL."],
            ["Staging", "Ambiente de pruebas que replica producción."],
            ["RTO / RPO", "Tiempo objetivo de recuperación y punto objetivo de recuperación."],
        ],
        [4.4, 12.0],
        caption="Glosario técnico",
        first_col_bold=True,
    )
    m.p(
        "Fin del documento. Para consultas sobre la operación funcional, revise el Manual de "
        "Usuario; para cambios de alcance o configuración, utilice el procedimiento de control de "
        "cambios del hospital.",
        size=9,
    )

    return m


if __name__ == "__main__":
    build_manual(DOCX, PDF, build)
