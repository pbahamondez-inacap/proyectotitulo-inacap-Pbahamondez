"""Genera el Manual de Usuario del SGSI (DOCX y PDF)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from manual_docx import ManualBuilder, build_manual  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "Documentacion" / "Entregas" / "Manuales" / "img" / "optimized"
OUT = ROOT / "Documentacion" / "Entregas" / "Manuales"
DOCX = OUT / "Manual_de_Usuario_SGSI.docx"
PDF = OUT / "Manual_de_Usuario_SGSI.pdf"
VERSION = "1.0"
DATE = "Diciembre de 2026"


def build(pages):
    m = ManualBuilder(
        DOCX,
        "Manual de Usuario — SGSI",
        "Manual de Usuario · SGSI",
        VERSION,
        DATE,
        ROOT / "sgsi" / "frontend" / "public" / "logo-hfb.png",
    )

    m.cover(
        "Hospital Clínico Félix Bulnes Cerda",
        "Manual de\nUsuario",
        "Sistema de Gestión de Seguridad de la Información (SGSI)",
        [
            ("Elaborado por", "Priscila Bahamondez"),
            ("Mandante", "Miguel Godoy — Encargado de Ciberseguridad"),
            ("Programa", "Proyecto de Título TIHI84 · INACAP"),
            ("Institución", "Hospital Clínico Félix Bulnes Cerda"),
        ],
        "Documento de uso interno. Su reproducción total o parcial requiere autorización del "
        "Encargado de Ciberseguridad.",
    )

    m.page_break()
    m.document_control(
        [["1.0", "04-12-2026", "Priscila Bahamondez",
          "Versión inicial del manual, alineada con el alcance de la ES2: nueve módulos, "
          "cinco roles y canal público de reporte."]],
        [["Miguel Godoy", "Encargado de Ciberseguridad", "", ""]],
        "Este manual describe el uso funcional del SGSI en su versión 1.1.0 y se complementa con "
        "el Manual de Instalación, que cubre los prerrequisitos y la puesta en marcha del sistema.",
    )
    m.table(
        ["Documento", "Contenido", "Ubicación"],
        [
            ["Manual de Instalación SGSI", "Prerrequisitos, instalación, configuración y operación",
             "Documentación / Manuales"],
            ["README técnico del repositorio", "Estructura del código, módulos y endpoints",
             "sgsi/README.md"],
            ["Plan de pruebas ES2", "Casos de prueba y criterios de aceptación",
             "Entregable 11"],
            ["Plan de implementación", "Fases de despliegue y disponibilidad", "Entregable 13"],
        ],
        [5.2, 7.4, 3.8],
        caption="Documentos relacionados",
    )
    m.table(
        ["Destinatario", "Rol en el sistema", "Uso del manual"],
        [
            ["Encargado de Ciberseguridad", "encargado", "Operación completa y administración funcional"],
            ["Administrador de Contratos", "admin_contratos", "Gestión de terceros y consulta general"],
            ["Referente Técnico", "referente_tecnico", "Consulta de controles, incidentes y reportes"],
            ["Director/a", "director", "Seguimiento ejecutivo y reportería"],
            ["Administrador de Sistema", "admin_sistema", "Gestión de cuentas y auditoría"],
            ["Personal de soporte TI", "—", "Referencia funcional y atención de primer nivel"],
        ],
        [5.4, 4.0, 7.0],
        caption="Distribución y audiencias",
    )

    m.page_break()
    m.start_toc()

    # ------------------------------------------------------------------ 1
    m.h1("Introducción")
    m.lead(
        "El SGSI es la plataforma institucional del Hospital Clínico Félix Bulnes Cerda para "
        "gestionar la seguridad de la información. Este manual explica cómo utilizarla en el "
        "trabajo diario, desde el inicio de sesión hasta la operación de cada módulo."
    )
    m.h2("Propósito")
    m.p(
        "Entregar a los usuarios una guía clara, ordenada y verificable para operar el SGSI, "
        "conocer sus módulos, entender los permisos de cada rol y aplicar las buenas prácticas "
        "que permiten mantener la trazabilidad y la calidad de la información registrada."
    )
    m.p("El manual busca además reducir los errores de operación y apoyar la capacitación de nuevos usuarios.")
    m.h2("Alcance")
    m.p(
        "El documento cubre la aplicación web completa: acceso, panel de resumen, controles "
        "ISO/IEC 27001, incidentes, terceros, controles de personas, reportería, ticketera, "
        "usuarios, auditoría y el canal público de reporte. Aplica tanto al ambiente de "
        "demostración como al ambiente de producción."
    )
    m.p("Quedan fuera del alcance de este manual:")
    m.bullets([
        "La instalación, configuración y mantención de servidores, base de datos, Nginx o certificados TLS; estos temas se abordan en el **Manual de Instalación**.",
        "La administración de la red institucional, el correo corporativo y los respaldos de infraestructura, que corresponden a TI.",
        "La definición de políticas internas del hospital; el sistema las registra y evidencia, pero no las reemplaza.",
    ])
    m.h2("Público objetivo")
    m.p(
        "El manual está dirigido a los cinco roles definidos en el sistema y al personal de apoyo "
        "que participa en la operación o en auditorías. Cada lector puede consultar las secciones "
        "de su rol y usar la matriz de permisos como referencia rápida."
    )
    m.table(
        ["Audiencia", "Interés principal"],
        [
            ["Encargado de Ciberseguridad", "Operar todos los módulos, gestionar tickets y convertir denuncias en incidentes."],
            ["Administrador de Contratos", "Mantener el registro de proveedores y el cumplimiento de cláusulas."],
            ["Referente Técnico y Director/a", "Consultar el estado del SGSI, la madurez y los reportes ejecutivos."],
            ["Administrador de Sistema", "Crear y mantener cuentas, restablecer contraseñas y revisar la auditoría."],
            ["Soporte TI y auditores", "Comprender el flujo funcional y verificar controles y registros."],
        ],
        [5.2, 11.2],
        caption="Audiencias del manual",
    )
    m.h2("Convenciones del manual")
    m.p("Para facilitar la lectura se utilizan las siguientes convenciones:")
    m.table(
        ["Convención", "Significado", "Ejemplo"],
        [
            ["**Negrita**", "Nombre de un botón, opción, campo o sección de la interfaz.", "**Guardar**, **Nuevo incidente**"],
            ["`Código`", "Ruta, nombre técnico, valor de configuración o comando.", "`/reportar`, `TCK-2026-00001`"],
            ["1. 2. 3.", "Pasos que deben ejecutarse en orden.", "Secuencia de registro"],
            ["☐", "Elemento de verificación o lista de comprobación.", "Checklist de instalación"],
            ["Nota / Advertencia", "Información relevante o acción que evita pérdida de datos.", "Recuadros de color"],
        ],
        [3.4, 8.2, 4.8],
        caption="Convenciones de formato",
    )
    m.callout(
        "Antes de comenzar:",
        "utilice siempre la dirección institucional del SGSI, mantenga su navegador actualizado y "
        "nunca comparta su contraseña. Si detecta un acceso extraño, repórtelo de inmediato al "
        "Encargado de Ciberseguridad.",
        "info",
    )

    # ------------------------------------------------------------------ 2
    m.h1("Descripción general del sistema")
    m.h2("¿Qué es el SGSI?")
    m.p(
        "El SGSI es una aplicación web de tipo **GRC** (Governance, Risk and Compliance) que "
        "centraliza la gestión de la seguridad de la información del hospital. Reemplaza las "
        "planillas y correos dispersos por un registro único, auditable y con control de acceso "
        "basado en roles."
    )
    m.p("Sus objetivos principales son:")
    m.bullets([
        "Medir el nivel de madurez de los controles del Anexo A de ISO/IEC 27001:2022.",
        "Registrar incidentes de ciberseguridad y calcular los plazos legales de la Ley N.º 21.663.",
        "Mantener evidencia ordenada de controles, proveedores y ciclo de vida del personal.",
        "Habilitar un canal confidencial para que funcionarios y usuarios reporten incidentes o denuncias.",
        "Generar reportes exportables para auditorías internas y externas.",
    ])
    m.h2("Módulos y funciones")
    m.p(
        "La plataforma se organiza en nueve módulos. La visibilidad de cada uno depende del rol "
        "de la cuenta, según se detalla en la sección 3."
    )
    m.table(
        ["Módulo", "Función principal", "Acceso"],
        [
            ["Resumen", "Indicadores de madurez, incidentes, terceros y gráficos del estado del SGSI.", "Roles de negocio"],
            ["Controles ISO 27001", "Catálogo de controles, estado, responsable y evidencias adjuntas.", "Lectura general; escritura del encargado"],
            ["Incidentes", "Registro, clasificación ANCI, plazos legales e importación CSV.", "Lectura general; escritura del encargado"],
            ["Terceros y proveedores", "Contratos, cláusulas de seguridad y estado de cumplimiento.", "Lectura general; escritura del encargado y de contratos"],
            ["Controles de personas", "Ciclo de vida del personal y sus controles asociados.", "Lectura general; escritura del encargado"],
            ["Reportería", "Resumen ejecutivo y exportación de reportes en CSV.", "Roles de negocio"],
            ["Ticketera", "Bandeja confidencial de denuncias y reportes; notificaciones y conversión a incidente.", "Solo encargado"],
            ["Usuarios", "Cuentas, roles, restablecimiento de contraseña y auditoría.", "Solo administrador de sistema"],
            ["Canal público", "Formulario anónimo de reporte y consulta de seguimiento.", "Sin autenticación"],
        ],
        [3.8, 9.4, 3.2],
        caption="Módulos del SGSI",
        keep_together=False,
    )
    m.h2("Arquitectura de uso")
    m.p(
        "El SGSI es una aplicación **cliente-servidor**: el usuario solo necesita un navegador web; "
        "toda la lógica, los datos y los archivos se almacenan en los servidores institucionales. "
        "No se instala software en el puesto de trabajo."
    )
    m.p(
        "La comunicación con la plataforma se realiza mediante HTTPS. Al iniciar sesión, el servidor "
        "entrega un token de acceso que identifica al usuario y su rol durante la sesión. El sistema "
        "no almacena la contraseña en el navegador."
    )
    m.bullets([
        "**Acceso interna:** los usuarios del hospital ingresan por la red institucional o VPN.",
        "**Canal público:** el formulario `/reportar` no requiere sesión y no registra la identidad del emisor.",
        "**Datos centralizados:** los cambios quedan disponibles para todos los usuarios autorizados en tiempo real.",
        "**Auditoría:** las acciones sensibles sobre cuentas quedan registradas en la bitácora.",
    ])
    m.h2("Requisitos del puesto de trabajo")
    m.table(
        ["Requisito", "Mínimo", "Recomendado"],
        [
            ["Navegador", "Chrome, Edge o Firefox actualizado; Safari 16 o superior.", "Última versión estable del navegador institucional."],
            ["Resolución de pantalla", "1366 × 768 píxeles.", "1920 × 1080 píxeles."],
            ["Conectividad", "Acceso a la red del hospital o VPN institucional.", "Conexión por cable o Wi-Fi corporativa."],
            ["Almacenamiento local", "Sin requisito para la aplicación.", "Espacio para descargar reportes y evidencias."],
            ["Programas auxiliares", "Lector de PDF y planilla de cálculo para archivos CSV.", "Microsoft Excel o LibreOffice Calc."],
            ["Configuración del navegador", "Cookies y almacenamiento local habilitados.", "Bloqueador de ventanas emergentes desactivado para el dominio del SGSI."],
        ],
        [4.0, 6.4, 6.0],
        caption="Requisitos del puesto de trabajo",
    )
    m.callout(
        "Importante:",
        "el SGSI no requiere instalación en el computador del usuario. Si la página no carga, "
        "verifique la conexión a la red institucional y la dirección URL antes de contactar a soporte.",
        "tip",
    )

    # ------------------------------------------------------------------ 3
    m.h1("Roles y permisos")
    m.h2("Roles definidos")
    m.p(
        "El acceso se controla mediante **RBAC** (Role-Based Access Control). Cada cuenta tiene un "
        "solo rol y el servidor valida los permisos en cada solicitud, aunque la interfaz también "
        "oculta las acciones no permitidas."
    )
    m.table(
        ["Rol", "Descripción", "Alcance principal"],
        [
            ["`encargado` — Encargado de Ciberseguridad", "Responsable de la operación del SGSI y del canal de denuncias.", "Escritura en todos los módulos de negocio y en la ticketera."],
            ["`admin_contratos` — Administrador de Contratos", "Gestiona la relación con proveedores y sus cláusulas de seguridad.", "Escritura en Terceros; lectura en el resto."],
            ["`referente_tecnico` — Referente Técnico", "Apoya la evaluación técnica de controles e incidentes.", "Solo lectura en módulos de negocio."],
            ["`director` — Director/a", "Revisa el estado del SGSI y los reportes para la toma de decisiones.", "Solo lectura en módulos de negocio."],
            ["`admin_sistema` — Administrador de Sistema", "Administra cuentas y accesos; no accede a datos de negocio.", "Solo módulo Usuarios y auditoría."],
        ],
        [4.6, 6.6, 5.2],
        caption="Roles del sistema",
    )
    m.h2("Matriz de permisos")
    m.p(
        "La siguiente matriz resume el acceso por módulo. **R** significa lectura, **W** escritura "
        "(crear, editar o eliminar) y **—** sin acceso. La escritura incluye las acciones propias "
        "del módulo, como importar CSV, subir evidencias o convertir tickets."
    )
    m.table(
        ["Módulo", "Encargado", "Admin. contratos", "Referente", "Director", "Admin. sistema"],
        [
            ["Resumen", "R", "R", "R", "R", "—"],
            ["Controles ISO 27001", "R/W", "R", "R", "R", "—"],
            ["Incidentes", "R/W", "R", "R", "R", "—"],
            ["Terceros y proveedores", "R/W", "R/W", "R", "R", "—"],
            ["Controles de personas", "R/W", "R", "R", "R", "—"],
            ["Reportería y exportaciones", "R", "R", "R", "R", "—"],
            ["Ticketera", "R/W", "—", "—", "—", "—"],
            ["Usuarios y auditoría", "—", "—", "—", "—", "R/W"],
            ["Canal público `/reportar`", "Público", "Público", "Público", "Público", "Público"],
        ],
        [4.4, 2.5, 2.7, 2.3, 2.1, 2.4],
        caption="Matriz de permisos por módulo y rol",
        align_center_cols=[1, 2, 3, 4, 5],
    )
    m.callout(
        "El administrador de sistema no es un superusuario:",
        "su cuenta solo administra cuentas y auditoría. No puede ver controles, incidentes, "
        "proveedores, personas, reportes ni tickets. Esta separación protege la confidencialidad "
        "de los datos del SGSI.",
        "warning",
    )
    m.h2("Recomendaciones por rol")
    m.table(
        ["Rol", "Tareas periódicas recomendadas"],
        [
            ["Encargado", "Revisar tickets a diario; actualizar incidentes y plazos; mantener evidencias de controles; revisar la madurez mensualmente."],
            ["Admin. contratos", "Actualizar cláusulas al renovar contratos; revisar proveedores con cumplimiento pendiente o parcial."],
            ["Referente técnico", "Consultar controles técnicos, incidentes abiertos y reportes; aportar antecedentes al encargado."],
            ["Director/a", "Revisar el resumen ejecutivo y la evolución de la madurez; usar los reportes en comités."],
            ["Admin. sistema", "Crear cuentas solo con solicitud formal; deshabilitar cuentas de personal desvinculado; revisar la auditoría."],
        ],
        [4.2, 12.2],
        caption="Recomendaciones de uso por rol",
    )

    # ------------------------------------------------------------------ 4
    m.h1("Acceso al sistema")
    m.h2("Inicio de sesión")
    m.p(
        "El acceso se realiza desde un navegador web con las credenciales institucionales entregadas "
        "por el administrador de sistema."
    )
    m.image(IMG / "01-login.jpg", "Pantalla de inicio de sesión del SGSI.", 16.0)
    m.steps([
        "Abra el navegador e ingrese a la dirección del SGSI. En el ambiente de demostración es `http://localhost:5173`; en producción, la URL HTTPS institucional.",
        "En la pantalla de bienvenida escriba su **Usuario** y **Contraseña**.",
        "Presione **Ingresar al sistema**. Si las credenciales son correctas, el sistema lo dirigirá a su pantalla inicial según el rol.",
        "Si aparece el mensaje **Credenciales inválidas**, revise el usuario, la contraseña y que la cuenta esté activa. El sistema no indica cuál dato es incorrecto por seguridad.",
    ])
    m.callout(
        "Pantalla inicial según rol:",
        "el **encargado** ingresa directamente a la Ticketera; el **administrador de sistema** a "
        "Usuarios; los demás roles al Resumen. También puede navegar a cualquier módulo permitido "
        "desde el menú lateral.",
        "info",
    )
    m.h2("Cierre de sesión")
    m.p(
        "Para salir, presione **Salir** en la esquina superior derecha. El sistema elimina el token "
        "de la sesión y lo devuelve a la pantalla de inicio de sesión. Cierre también el navegador "
        "si utiliza un equipo compartido."
    )
    m.callout(
        "No cierre la sesión solo cerrando la pestaña:",
        "en equipos compartidos, use siempre **Salir** para invalidar el acceso en el navegador.",
        "warning",
    )
    m.h2("Sesión y expiración")
    m.p(
        "La sesión tiene una vigencia predeterminada de **480 minutos** (8 horas), configurable por "
        "el administrador. Al expirar, la siguiente acción redirige al inicio de sesión y los datos "
        "no guardados de un formulario se pierden."
    )
    m.bullets([
        "Guarde los formularios antes de ausentarse por periodos prolongados.",
        "Si el sistema indica **Sesión expirada**, vuelva a ingresar con sus credenciales.",
        "No comparta su sesión ni deje el equipo desbloqueado.",
    ])
    m.h2("Contraseñas y restablecimiento")
    m.p(
        "El SGSI no cuenta con autoservicio de recuperación de contraseña. Si olvida su clave o "
        "necesita cambiarla, solicite el restablecimiento al **administrador de sistema** por el "
        "canal institucional definido."
    )
    m.bullets([
        "La contraseña inicial definida por el administrador debe tener al menos **8 caracteres**; se recomienda usar 12 o más.",
        "Combine mayúsculas, minúsculas, números y símbolos, y evite datos personales o palabras del diccionario.",
        "No reutilice la contraseña del SGSI en otros sistemas.",
        "El administrador nunca debe solicitar su contraseña por correo, teléfono ni mensajería.",
        "Si sospecha que su clave fue comprometida, solicite el cambio de inmediato y reporte el hecho.",
    ])
    m.h2("Navegación general")
    m.p(
        "La interfaz se compone de una barra lateral de navegación, una barra superior con la "
        "identidad del usuario y un área de contenido."
    )
    m.table(
        ["Elemento", "Función"],
        [
            ["Barra lateral", "Acceso a los módulos permitidos según el rol. El elemento activo se resalta en color."],
            ["Encabezado", "Nombre del sistema y del hospital; identifica la página en la que se encuentra."],
            ["Menú de usuario", "Muestra el nombre, el rol, el selector de tema claro/oscuro y el botón **Salir**."],
            ["Contador de tickets", "En el encargado, muestra los tickets pendientes de revisión junto a **Ticketera**."],
            ["Reportar anónimamente", "Acceso directo al formulario público; no está disponible para el administrador de sistema."],
            ["Tema claro/oscuro", "Cambia la apariencia de la interfaz y conserva la preferencia en el navegador."],
        ],
        [4.8, 11.6],
        caption="Elementos de la interfaz",
    )

    # ------------------------------------------------------------------ 5
    m.h1("Resumen (panel de control)")
    m.p(
        "El módulo **Resumen** entrega una vista ejecutiva del estado del SGSI. Está disponible para "
        "los cuatro roles de negocio y es la pantalla de inicio de todos ellos excepto del encargado, "
        "que ingresa a la Ticketera."
    )
    m.h2("Indicadores")
    m.table(
        ["Indicador", "Qué mide", "Cómo interpretarlo"],
        [
            ["Madurez global del SGSI", "Porcentaje ponderado de avance de todos los controles.", "Mientras más alto, mayor proporción de controles implementados o gestionados."],
            ["Controles ISO 27001", "Cantidad total de controles registrados en el catálogo.", "Debe reflejar el alcance del Anexo A adoptado por el hospital."],
            ["Incidentes abiertos", "Incidentes cuyo estado no es Resuelto ni Cerrado.", "Mide la carga operativa actual del equipo."],
            ["Incidentes vencidos", "Incidentes cuyo plazo legal de reporte ya expiró sin reporte registrado.", "Requiere acción inmediata; se muestra con énfasis de alerta."],
            ["Terceros con brechas", "Proveedores con cumplimiento pendiente, parcial o no cumple.", "Identifica contratos que requieren seguimiento o regularización."],
        ],
        [5.0, 5.5, 5.9],
        caption="Indicadores del panel de Resumen",
    )
    m.image(IMG / "04-dashboard.jpg", "Panel de Resumen con indicadores, gráficos e incidentes recientes.", 16.4)
    m.h2("Gráficos de madurez")
    m.p(
        "El panel presenta tres visualizaciones que se actualizan al cargar la página. Al pasar el "
        "cursor sobre las barras o porciones se muestra el valor exacto."
    )
    m.bullets([
        "**Madurez por dominio (%):** compara Organizacional, Personas, Físico y Tecnológico.",
        "**Controles por estado:** distribuye los controles entre No iniciado, Iniciado, Implementado y Gestionado.",
        "**Distribución de controles por dominio:** muestra el peso relativo de cada dominio en el catálogo.",
    ])
    m.p(
        "La madurez se calcula ponderando cada control según su estado: No iniciado = 0; Iniciado = "
        "0,33; Implementado = 0,67; Gestionado = 1,0. Por eso un control gestionado aporta el doble "
        "que uno implementado."
    )
    m.h2("Incidentes recientes")
    m.p(
        "La tabla inferior muestra los cinco incidentes con detección más reciente, con su "
        "severidad, estado, fecha de detección y plazo de reporte. El enlace **Ver todos** abre el "
        "módulo de Incidentes con la lista completa."
    )

    # ------------------------------------------------------------------ 6
    m.h1("Controles ISO/IEC 27001")
    m.p(
        "Este módulo mantiene el catálogo de controles del Anexo A de ISO/IEC 27001:2022, su estado "
        "de implementación, el responsable y las evidencias que sustentan su cumplimiento."
    )
    m.h2("Consultar y filtrar")
    m.p(
        "La vista principal lista los controles con su código, título, dominio, grupo, estado, "
        "responsable y cantidad de evidencias. Los filtros se aplican automáticamente al escribir "
        "o seleccionar una opción."
    )
    m.bullets([
        "**Buscar:** filtra por código, título o descripción.",
        "**Dominio:** Organizacional, Personas, Físico o Tecnológico.",
        "**Estado:** No iniciado, Iniciado, Implementado o Gestionado.",
        "**Evidencias:** muestra el número de evidencias registradas; el botón abre el detalle.",
    ])
    m.image(IMG / "05-controles.jpg", "Catálogo de controles ISO/IEC 27001 con filtros y acciones.", 16.4)
    m.h2("Registrar un control")
    m.p(
        "La creación y edición de controles está reservada al rol **encargado**. Para registrar un "
        "control, presione **+ Nuevo control** y complete el formulario."
    )
    m.image(IMG / "06-controles-nuevo.jpg", "Formulario de creación de un control ISO/IEC 27001.", 16.0)
    m.steps([
        "Presione **+ Nuevo control** en la esquina superior derecha.",
        "Complete el **Título** (obligatorio) y, si corresponde, el código del control (por ejemplo, `A.5.1`).",
        "Seleccione el **Dominio** y el **Estado** inicial.",
        "Indique el **Grupo** del Anexo A, el **Responsable** y una **Descripción** del control.",
        "Agregue **Notas** si necesita contexto adicional.",
        "Presione **Guardar**. El control aparece de inmediato en la tabla.",
    ])
    m.table(
        ["Campo", "Obligatorio", "Descripción"],
        [
            ["Código", "No", "Identificador del control, por ejemplo `A.5.1`."],
            ["Título", "Sí", "Nombre del control según el Anexo A."],
            ["Dominio", "No", "Organizacional, Personas, Físico o Tecnológico."],
            ["Estado", "No", "Nivel de avance: No iniciado, Iniciado, Implementado o Gestionado."],
            ["Grupo", "No", "Agrupación del Anexo A a la que pertenece el control."],
            ["Responsable", "No", "Persona o área accountable del control."],
            ["Descripción", "No", "Propósito y alcance del control."],
            ["Notas", "No", "Observaciones, brechas o acciones pendientes."],
        ],
        [3.0, 2.6, 10.8],
        caption="Campos del formulario de control",
        align_center_cols=[1],
    )
    m.h2("Editar o eliminar un control")
    m.p(
        "Los botones **Editar** y **Eliminar** aparecen solo para el encargado en cada fila de la "
        "tabla."
    )
    m.bullets([
        "**Editar** abre el mismo formulario con los datos cargados; al guardar se actualiza la fecha de modificación.",
        "**Eliminar** solicita confirmación y borra el control junto con sus evidencias asociadas. Esta acción no se puede deshacer.",
        "Para conservar la trazabilidad, se recomienda cambiar el estado o registrar una nota antes de eliminar un control que ya no aplica.",
    ])
    m.h2("Gestionar evidencias")
    m.p(
        "Las evidencias respaldan el estado declarado del control. El botón **Evidencias** abre una "
        "ventana con el listado y el formulario de carga."
    )
    m.image(IMG / "07-controles-evidencias.jpg", "Ventana de evidencias de un control con formulario de carga.", 16.0)
    m.steps([
        "Seleccione **Evidencias** en la fila del control.",
        "Revise el listado: nombre, tipo, descripción, fecha y opción de descarga.",
        "En **Agregar evidencia**, escriba el **Nombre** (obligatorio) y seleccione el **Tipo**: Documento, Acta, Registro, Capacitación u Otro.",
        "Adjunte un archivo si corresponde. El archivo es opcional: puede registrar la evidencia sin documento.",
        "Agregue una **Descripción** que permita entender qué demuestra la evidencia.",
        "Presione **Subir evidencia**. La evidencia queda asociada al control y se actualiza el contador.",
    ])
    m.callout(
        "Buenas prácticas de evidencia:",
        "use nombres descriptivos (por ejemplo, “Acta comité de seguridad 2026-11”), adjunte "
        "documentos vigentes y evite almacenar datos personales o clínicos innecesarios. Una "
        "evidencia sin archivo sigue siendo válida si describe el registro institucional.",
        "tip",
    )
    m.table(
        ["Estado del control", "Peso en la madurez", "Uso recomendado"],
        [
            ["No iniciado", "0,00", "Control identificado, sin actividades iniciadas."],
            ["Iniciado", "0,33", "Existen acciones preliminares o un plan aprobado."],
            ["Implementado", "0,67", "El control opera y cuenta con evidencia."],
            ["Gestionado", "1,00", "Se monitorea, mide y mejora de forma continua."],
        ],
        [4.6, 4.0, 7.8],
        caption="Estados del control y su efecto en la madurez",
        align_center_cols=[1],
    )

    # ------------------------------------------------------------------ 7
    m.h1("Incidentes de ciberseguridad")
    m.p(
        "El módulo de **Incidentes** registra y clasifica los incidentes de ciberseguridad, calcula "
        "automáticamente los plazos legales de la Ley N.º 21.663 y permite hacer seguimiento hasta "
        "su cierre o reporte."
    )
    m.h2("Bandeja de incidentes")
    m.image(IMG / "08-incidentes.jpg", "Bandeja de incidentes con filtros, plazos y acciones.", 16.4)
    m.p(
        "La tabla muestra título y descripción, severidad, categoría, sistema afectado, fecha de "
        "detección, estado y plazo de reporte. Cuando el plazo está vencido, aparece la etiqueta "
        "**Vencido** en color rojo."
    )
    m.bullets([
        "**Buscar:** filtra por título o descripción.",
        "**Severidad:** Baja, Media, Alta o Crítica.",
        "**Estado:** Registrado, En análisis, Contenido, Resuelto, Reportado o Cerrado.",
        "**Marcar reportado:** disponible para el encargado mientras el incidente no esté reportado ni cerrado.",
    ])
    m.h2("Registrar un incidente")
    m.image(IMG / "09-incidentes-nuevo.jpg", "Formulario de registro de un incidente de ciberseguridad.", 16.0)
    m.steps([
        "Presione **+ Nuevo incidente** (solo rol encargado).",
        "Escriba un **Título** breve y claro (obligatorio).",
        "Seleccione la **Severidad** y la **Categoría** según la taxonomía ANCI.",
        "Indique el **Alcance** (interno, externo o proveedor) y el **Sistema afectado**.",
        "Ajuste la **Fecha de detección**. Por defecto se propone la fecha y hora actuales.",
        "Registre el **Estado** inicial y marque **Reportado a la ANCI** si ya fue reportado.",
        "Agregue una **Descripción** del hecho y las **Notas** que correspondan.",
        "Presione **Guardar**. El sistema calcula de inmediato los plazos legales.",
    ])
    m.table(
        ["Campo", "Obligatorio", "Descripción"],
        [
            ["Título", "Sí", "Resumen del incidente."],
            ["Severidad", "No", "Baja, Media, Alta o Crítica; determina el plazo de reporte."],
            ["Categoría (taxonomía ANCI)", "No", "malware, phishing, ransomware, acceso no autorizado, denegación de servicio, filtración de datos, ingeniería social u otro."],
            ["Alcance", "No", "interno, externo o proveedor."],
            ["Sistema afectado", "No", "Aplicación, equipo o servicio involucrado."],
            ["Fecha de detección", "No", "Base para el cálculo de la alerta temprana y del plazo de reporte."],
            ["Estado", "No", "Situación actual del incidente."],
            ["Reportado a la ANCI", "No", "Marca el incidente como reportado ante la autoridad."],
            ["Descripción y Notas", "No", "Detalle del hecho y observaciones de gestión."],
        ],
        [4.4, 2.4, 9.6],
        caption="Campos del formulario de incidente",
        align_center_cols=[1],
    )
    m.h2("Plazos legales y reporte a la ANCI")
    m.p(
        "El sistema calcula dos hitos a partir de la **fecha de detección**: la alerta temprana y el "
        "plazo de reporte. El cálculo se muestra en la tabla y en el detalle del incidente."
    )
    m.table(
        ["Hito", "Plazo", "Aplica a"],
        [
            ["Alerta temprana", "3 horas desde la detección", "Todos los incidentes."],
            ["Reporte legal", "72 horas desde la detección", "Severidad Alta o Crítica."],
            ["Reporte legal", "15 días desde la detección", "Severidad Media o Baja."],
        ],
        [4.2, 6.4, 5.8],
        caption="Plazos legales de la Ley N.º 21.663",
    )
    m.p(
        "Un incidente se considera **vencido** cuando el plazo de reporte ya pasó y no está "
        "reportado ni cerrado, y no tiene la marca **Reportado a la ANCI**. El botón **Marcar "
        "reportado** registra la fecha de reporte, cambia el estado a **Reportado** y detiene el "
        "cómputo de vencimiento."
    )
    m.callout(
        "El SGSI no envía el reporte a la ANCI:",
        "calcula y controla los plazos, pero el reporte oficial se realiza por el canal que defina "
        "el hospital ante la ANCI. Una vez enviado, registre la acción con **Marcar reportado** para "
        "dejar la trazabilidad en el sistema.",
        "warning",
    )
    m.h2("Importación masiva desde CSV")
    m.p(
        "El encargado puede cargar varios incidentes desde un archivo CSV. Cada fila válida se "
        "registra como un incidente mediante el mismo formulario del sistema; la importación es "
        "secuencial y no reemplaza registros existentes."
    )
    m.image(IMG / "10-incidentes-importar.jpg", "Ventana de importación masiva de incidentes desde CSV.", 16.0)
    m.steps([
        "Presione **Importar CSV** en el módulo de Incidentes.",
        "Descargue la **plantilla CSV** si es la primera vez; mantiene los encabezados exactos.",
        "Complete una fila por incidente y guarde el archivo en formato CSV UTF-8, separado por comas.",
        "Seleccione el archivo. El sistema muestra una vista previa de las filas válidas y los errores detectados.",
        "Revise la vista previa y presione **Importar N incidente(s)**.",
        "Al finalizar, revise el resultado: cuántos se importaron y qué filas fallaron.",
    ])
    m.table(
        ["Columna", "Obligatoria", "Formato o valores aceptados"],
        [
            ["`titulo`", "Sí", "Texto libre."],
            ["`severidad`", "Sí", "`baja`, `media`, `alta` o `critica`."],
            ["`fecha_deteccion`", "Sí", "`AAAA-MM-DD` o `AAAA-MM-DD HH:MM`; sin hora se asume 00:00."],
            ["`descripcion`", "No", "Texto libre."],
            ["`categoria`", "No", "Texto libre de la taxonomía ANCI."],
            ["`alcance`", "No", "`interno` (por defecto), `externo` o `proveedor`."],
            ["`sistema_afectado`", "No", "Texto libre."],
            ["`estado`", "No", "`registrado` (por defecto), `en_analisis`, `contenido`, `resuelto`, `reportado` o `cerrado`."],
            ["`reportado_anci`", "No", "`SI`/`NO`, `true`/`false` o `1`/`0`; por defecto `NO`."],
            ["`notas`", "No", "Texto libre."],
        ],
        [3.6, 2.4, 10.4],
        caption="Columnas del archivo CSV de incidentes",
        align_center_cols=[1],
    )
    m.callout(
        "Importación parcial:",
        "las filas con error se omiten y las válidas se importan. Revise siempre el resumen final; "
        "si una fila falla, corrija el archivo y vuelva a importar solo esas filas para no duplicar "
        "los incidentes ya creados.",
        "warning",
    )
    m.h2("Buenas prácticas")
    m.bullets([
        "Registre el incidente dentro de las primeras 3 horas desde su detección, aunque la información esté incompleta.",
        "Actualice el estado a medida que avanza la contención, erradicación y recuperación.",
        "Use la categoría ANCI que mejor describa el hecho; si no encaja, use `otro` y explique en la descripción.",
        "No incluya nombres de pacientes, credenciales ni datos sensibles innecesarios en la descripción.",
        "Marque **Reportado a la ANCI** solo cuando el reporte oficial haya sido enviado.",
        "Vincule las evidencias técnicas al control correspondiente cuando aporten valor de auditoría.",
    ])

    # ------------------------------------------------------------------ 8
    m.h1("Terceros y proveedores")
    m.p(
        "El módulo de **Terceros y proveedores** registra los contratos con proveedores y evalúa el "
        "cumplimiento de las cláusulas de seguridad exigidas por el hospital."
    )
    m.h2("Consultar proveedores")
    m.image(IMG / "11-terceros.jpg", "Listado de terceros y proveedores con su estado de cumplimiento.", 16.4)
    m.p(
        "La tabla muestra nombre y contacto, RUT, tipo, contrato y vigencia, estado de cumplimiento "
        "y el número de cláusulas cumplidas sobre el total. Los filtros permiten buscar por nombre y "
        "por nivel de cumplimiento."
    )
    m.callout(
        "Identificadores técnicos:",
        "en la interfaz, el tipo de proveedor se muestra con su identificador interno "
        "(`proveedor_sistema`, `proveedor_servicio`, `proveedor_infraestructura`, `consultora`, "
        "`otro`). Use el que mejor represente la relación contractual.",
        "info",
    )
    m.h2("Registrar un proveedor")
    m.p(
        "Pueden crear y editar proveedores el **encargado** y el **administrador de contratos**. "
        "Presione **+ Nuevo proveedor** y complete el formulario."
    )
    m.table(
        ["Campo", "Obligatorio", "Descripción"],
        [
            ["Nombre", "Sí", "Razón social del proveedor o tercero."],
            ["RUT", "No", "Identificación tributaria."],
            ["Tipo", "No", "Categoría de la relación contractual."],
            ["Referencia de contrato", "No", "Número o identificador del contrato."],
            ["Contacto", "No", "Persona o medio de contacto responsable."],
            ["Estado de cumplimiento", "No", "Pendiente, Parcial, Cumple o No cumple."],
            ["Fecha inicio / término", "No", "Vigencia del contrato."],
            ["Cláusulas de seguridad", "No", "Lista de verificación de siete cláusulas."],
            ["Notas", "No", "Observaciones o compromisos adicionales."],
        ],
        [4.4, 2.4, 9.6],
        caption="Campos del registro de proveedor",
        align_center_cols=[1],
    )
    m.h2("Evaluar cláusulas y cumplimiento")
    m.p("El formulario incluye siete cláusulas de seguridad que se marcan cuando están presentes en el contrato:")
    m.bullets([
        "Acuerdo de confidencialidad (NDA).",
        "Tratamiento de datos personales.",
        "Reporte de incidentes de seguridad.",
        "Continuidad y niveles de servicio (SLA).",
        "Subcontratación autorizada.",
        "Derecho de auditoría.",
        "Devolución o eliminación de datos al término.",
    ])
    m.p(
        "El estado de cumplimiento es una evaluación del responsable y no se calcula automáticamente "
        "a partir de las cláusulas. Use **Parcial** cuando existan brechas menores y **No cumple** "
        "cuando la cláusula crítica esté ausente. Actualice el registro en cada renovación o "
        "evaluación anual."
    )

    # ------------------------------------------------------------------ 9
    m.h1("Controles de personas")
    m.p(
        "Este módulo registra los controles del ciclo de vida del personal: capacitación, "
        "verificación de antecedentes, condiciones de empleo, procesos disciplinarios, término de "
        "contrato y confidencialidad."
    )
    m.h2("Tipos de control")
    m.table(
        ["Tipo", "Uso"],
        [
            ["Capacitación", "Actividades de concientización y formación en seguridad."],
            ["Antecedentes", "Verificación previa al ingreso o durante la relación laboral."],
            ["Condiciones de empleo", "Cláusulas y compromisos de seguridad en el contrato."],
            ["Proceso disciplinario", "Incumplimientos y medidas aplicadas."],
            ["Término de contrato", "Devolución de activos, revocación de accesos y cierre de cuentas."],
            ["Confidencialidad", "Acuerdos de confidencialidad vigentes y su renovación."],
        ],
        [4.4, 12.0],
        caption="Tipos de control de personas",
    )
    m.h2("Registrar un control de personas")
    m.image(IMG / "12-personas.jpg", "Listado de controles de personas con filtros y acciones.", 16.4)
    m.steps([
        "Presione **+ Nuevo control de personas** (solo encargado).",
        "Seleccione el **Tipo** y el **Estado** del control.",
        "Escriba el **Título** (obligatorio) y una **Descripción**.",
        "Indique la **Fecha**, el **Responsable** y las **Notas**.",
        "Presione **Guardar**.",
    ])
    m.p(
        "El listado se puede filtrar por tipo y por estado. Los controles de personas complementan "
        "los controles A.6 del Anexo A y son evidencia directa para auditorías de recursos humanos "
        "y de seguridad."
    )

    # ------------------------------------------------------------------ 10
    m.h1("Reportería")
    m.p(
        "El módulo de **Reportería** entrega un resumen ejecutivo del estado del SGSI y permite "
        "descargar reportes en formato CSV, compatibles con Excel y otras herramientas de análisis."
    )
    m.h2("Resumen ejecutivo")
    m.image(IMG / "13-reportes.jpg", "Pantalla de Reportería con indicadores y exportaciones disponibles.", 16.4)
    m.p(
        "La parte superior muestra cuatro indicadores: madurez global, total de controles, "
        "incidentes vencidos y terceros con brechas. Son los mismos valores del panel de Resumen y "
        "se recalculan al abrir la página."
    )
    m.h2("Exportación de reportes CSV")
    m.p("Cada botón **Descargar CSV** genera un archivo con el registro completo del módulo, sin aplicar los filtros de otras pantallas.")
    m.table(
        ["Reporte", "Archivo generado", "Contenido"],
        [
            ["Controles ISO 27001", "`controles_sgsi.csv`", "Catálogo con dominio, estado y evidencias."],
            ["Incidentes", "`incidentes_sgsi.csv`", "Incidentes con severidad, estado y plazos."],
            ["Terceros / Proveedores", "`terceros_sgsi.csv`", "Cumplimiento de cláusulas por contrato."],
            ["Controles de Personas", "`personas_sgsi.csv`", "Ciclo de vida del personal."],
        ],
        [4.4, 5.0, 7.0],
        caption="Reportes disponibles para exportación",
    )
    m.p(
        "Los archivos se codifican en UTF-8 y usan coma como separador. Si al abrirlos en Excel "
        "aparecen caracteres extraños, importe el archivo como CSV UTF-8 en lugar de hacer doble "
        "clic."
    )
    m.h2("Uso en auditorías")
    m.bullets([
        "Descargue los reportes en la fecha de corte y consérvelos con el nombre y la fecha de generación.",
        "Use el reporte de controles para sustentar la madurez y las evidencias; el de incidentes, para los plazos legales.",
        "El reporte de terceros respalda la evaluación de proveedores; el de personas, los controles A.6.",
        "Los CSV no reemplazan las evidencias: son extractos de registro para análisis y respaldo.",
    ])

    # ------------------------------------------------------------------ 11
    m.h1("Ticketera")
    m.h2("Descripción general")
    m.p(
        "La **Ticketera** recibe las denuncias y los reportes enviados por el canal público. Es un "
        "módulo exclusivo del **encargado de ciberseguridad** y concentra la revisión, el "
        "seguimiento y la conversión de un ticket en incidente formal."
    )
    m.p(
        "Los tickets son anónimos por diseño: el sistema no almacena la identidad, la IP ni el "
        "user-agent del emisor. Cada ticket recibe un código público (`TCK-AAAA-00001`) y un código "
        "privado de seguimiento que solo conoce quien lo envió."
    )
    m.h2("Bandeja y filtros")
    m.image(IMG / "14-tickets.jpg", "Bandeja de la Ticketera con indicadores, filtros y notificaciones.", 16.4)
    m.p(
        "La bandeja muestra los tickets con su código y categoría, tipo, severidad percibida, estado "
        "y fecha de recepción. Los cuatro indicadores de estado permiten filtrar con un clic."
    )
    m.table(
        ["Indicador", "Significado"],
        [
            ["Registrados", "Tickets recibidos que aún no han sido revisados."],
            ["En análisis", "Tickets en revisión por el equipo de ciberseguridad."],
            ["Derivados", "Tickets convertidos en un incidente formal."],
            ["Cerrados", "Tickets resueltos o descartados, sin acciones pendientes."],
            ["Pendientes de revisión", "Tickets que requieren atención del encargado."],
        ],
        [4.6, 11.8],
        caption="Indicadores de la Ticketera",
    )
    m.bullets([
        "**Buscar:** filtra por código o área afectada.",
        "**Estado, tipo y severidad:** combinables entre sí.",
        "**Actualizar:** recarga la bandeja y las notificaciones.",
    ])
    m.h2("Notificaciones")
    m.p(
        "El panel derecho muestra las notificaciones pendientes de lectura. Cada notificación indica "
        "el código del ticket, el tipo, la severidad, la fecha y el medio (correo o bandeja interna)."
    )
    m.bullets([
        "El icono **↗** abre el detalle del ticket.",
        "El icono **✓** marca la notificación como leída y actualiza el contador del menú.",
        "El contador junto a **Ticketera** se actualiza cada 60 segundos y muestra los pendientes.",
        "Si el correo no está configurado, la notificación por bandeja sigue disponible.",
    ])
    m.h2("Detalle y seguimiento")
    m.image(IMG / "15-ticket-detalle.jpg", "Detalle de un ticket con adjuntos, notas internas y conversión a incidente.", 16.4)
    m.p(
        "El detalle presenta la categoría, el sistema o área, la fecha aproximada del hecho, el "
        "canal de origen, la descripción y los archivos adjuntos. También permite descargar cada "
        "adjunto y registrar notas internas."
    )
    m.table(
        ["Estado actual", "Acción disponible", "Estado siguiente"],
        [
            ["Registrado", "Iniciar análisis", "En análisis"],
            ["En análisis", "Cerrar el ticket", "Cerrado"],
            ["Derivado a incidente", "Sin transición manual", "—"],
            ["Cerrado", "Sin transición manual", "—"],
        ],
        [4.6, 7.4, 4.4],
        caption="Transiciones de estado de un ticket",
    )
    m.callout(
        "Notas internas:",
        "solo son visibles para el equipo de ciberseguridad. No incluyen la identidad del emisor y "
        "no se envían por correo. Úselas para documentar acciones, consultas y criterios de cierre.",
        "info",
    )
    m.h2("Conversión a incidente")
    m.p(
        "Cuando un ticket constituye un incidente de ciberseguridad, el encargado puede convertirlo "
        "en un incidente formal. La conversión crea el incidente y cambia el estado del ticket a "
        "**Derivado a incidente**."
    )
    m.steps([
        "Abra el detalle del ticket.",
        "En **Convertir en incidente formal**, seleccione la **Categoría ANCI**, la **Severidad** y el **Alcance**.",
        "Presione **Convertir en incidente** y confirme la acción.",
        "Revise el incidente creado en el módulo **Incidentes** y complete la gestión de plazos.",
    ])
    m.p(
        "El incidente resultante toma el título “Ticket <código>: <categoría>”, copia la descripción "
        "y el sistema afectado, y queda en estado **Registrado**. El ticket no puede convertirse dos "
        "veces ni convertirse si ya está cerrado."
    )
    m.h2("Buenas prácticas")
    m.bullets([
        "Revise la bandeja al inicio y al final de cada jornada.",
        "Priorice los tickets de severidad Alta o Crítica y los que involucren datos de pacientes.",
        "No modifique la descripción original del emisor; use notas internas para el análisis.",
        "Cierre el ticket cuando la acción esté resuelta y documentada; si deriva en incidente, continúe la gestión en el módulo de Incidentes.",
        "Mantenga la confidencialidad del contenido: no lo reenvíe fuera de los canales autorizados.",
    ])

    # ------------------------------------------------------------------ 12
    m.h1("Canal público de reporte")
    m.h2("Características y anonimato")
    m.p(
        "El canal público permite que cualquier funcionario o miembro de la comunidad hospitalaria "
        "reporte un incidente o una denuncia **sin iniciar sesión**. Está disponible en `/reportar` "
        "y no solicita nombre, RUT ni correo."
    )
    m.bullets([
        "No se almacena la IP, el user-agent ni la identidad del emisor.",
        "La aplicación no escribe las rutas públicas en su log de acceso; la configuración de Nginx recomendada desactiva el log de acceso de `/api/public/`.",
        "El contenido solo es visible para el equipo de ciberseguridad.",
        "El envío está limitado por defecto a **5 reportes cada 10 minutos** por cliente, para evitar abusos.",
    ])
    m.callout(
        "El anonimato protege al emisor, no los datos:",
        "no incluya contraseñas, datos de pacientes ni información de terceros que no sea necesaria "
        "para entender el hecho. Si el caso es crítico o está en curso, complemente el reporte con "
        "el canal telefónico institucional definido por el hospital.",
        "warning",
    )
    m.h2("Enviar un reporte")
    m.image(IMG / "02-reportar-publico.jpg", "Formulario público de reporte de incidentes y denuncias.", 15.0)
    m.table(
        ["Campo", "Obligatorio", "Descripción"],
        [
            ["Tipo de reporte", "Sí", "Denuncia o Reporte de incidente."],
            ["Categoría", "Sí", "Phishing, malware/ransomware, acceso no autorizado, fuga de información, uso indebido de datos, falla o caída de servicio, pérdida o robo de equipo, incumplimiento de políticas u Otros."],
            ["Descripción del hecho", "Sí", "Entre 20 y 5.000 caracteres; explique qué ocurrió y qué observó."],
            ["Sistema o área afectada", "No", "Por ejemplo, correo institucional o Urgencia."],
            ["Fecha y hora aproximada", "No", "Momento en que ocurrió el hecho."],
            ["Severidad percibida", "Sí", "Baja, Media, Alta o Crítica."],
            ["Medio de notificación", "Sí", "Correo electrónico y/o bandeja interna; al menos uno."],
            ["Archivos adjuntos", "No", "Hasta 5 archivos de 10 MB cada uno."],
        ],
        [4.2, 2.4, 9.8],
        caption="Campos del formulario público",
        align_center_cols=[1],
    )
    m.steps([
        "Ingrese a `/reportar` desde el navegador; no necesita credenciales.",
        "Seleccione el **Tipo de reporte** y la **Categoría**. Si elige **Otros**, especifique la categoría.",
        "Describa el hecho con el mayor detalle posible, sin incluir datos innecesarios.",
        "Indique el sistema o área, la fecha aproximada y la severidad percibida.",
        "Seleccione al menos un medio de notificación para el equipo de ciberseguridad.",
        "Adjunte archivos si aportan evidencia (opcional).",
        "Presione **Enviar reporte** y guarde el código de seguimiento que aparece en pantalla.",
    ])
    m.p("Formatos de archivo permitidos: PDF, PNG, JPG/JPEG, TXT, EML, MSG, DOCX, XLSX y CSV.")
    m.h2("Código de seguimiento")
    m.p(
        "Al enviar el reporte, el sistema muestra un **código de ticket** y un **código privado de "
        "seguimiento**. El primero es un identificador general; el segundo es la única forma de "
        "consultar el estado del reporte."
    )
    m.callout(
        "Guarde el código privado:",
        "no es posible recuperarlo por identidad, porque el sistema no registra quién envió el "
        "reporte. Si se pierde, no se podrá consultar el avance desde el canal público.",
        "warning",
    )
    m.h2("Consultar el estado")
    m.image(IMG / "03-seguimiento-publico.jpg", "Pantalla de consulta de seguimiento de un reporte.", 15.5)
    m.p(
        "Ingrese a **Consultar seguimiento** (`/reportar/seguimiento`) y pegue el código privado. La "
        "consulta muestra el código del ticket, el estado actual, el tipo, la fecha de recepción y la "
        "última actualización. Por privacidad, no muestra el contenido ni los adjuntos."
    )
    m.h2("Recomendaciones para el denunciante")
    m.bullets([
        "Use un equipo institucional y una conexión confiable; evite redes públicas.",
        "No enfrente al presunto responsable ni altere la evidencia.",
        "Guarde correos, capturas o mensajes originales y adjúntelos si es seguro hacerlo.",
        "No incluya datos de pacientes ni credenciales en la descripción.",
        "Consulte el estado con el código privado y manténgalo en un lugar seguro.",
    ])

    # ------------------------------------------------------------------ 13
    m.h1("Usuarios y auditoría")
    m.p(
        "El módulo de **Usuarios** está reservado al **administrador de sistema**. Permite crear "
        "cuentas, asignar roles, restablecer contraseñas, habilitar o deshabilitar usuarios y revisar "
        "la bitácora de cambios."
    )
    m.h2("Crear un usuario")
    m.image(IMG / "16-usuarios.jpg", "Panel de gestión de usuarios con pestañas de cuentas y auditoría.", 16.4)
    m.image(IMG / "17-usuarios-crear.jpg", "Formulario de creación de una cuenta de usuario.", 16.0)
    m.steps([
        "Presione **Crear usuario**.",
        "Ingrese el **Nombre completo** y el **Nombre de usuario** (único).",
        "Defina una **Contraseña inicial** de al menos 8 caracteres y comuníquela por un canal seguro.",
        "Seleccione el **Rol** que corresponda al cargo y a las funciones autorizadas.",
        "Presione **Crear usuario**.",
    ])
    m.table(
        ["Campo", "Obligatorio", "Descripción"],
        [
            ["Nombre completo", "Sí", "Nombre y apellidos de la persona."],
            ["Nombre de usuario", "Sí", "Identificador único para iniciar sesión."],
            ["Contraseña inicial", "Sí", "Mínimo 8 caracteres; solo se solicita al crear."],
            ["Rol", "Sí", "Encargado, Administrador de Contratos, Referente Técnico, Director/a o Administrador de Sistema."],
        ],
        [4.4, 2.4, 9.6],
        caption="Campos del formulario de usuario",
        align_center_cols=[1],
    )
    m.h2("Editar y restablecer contraseña")
    m.bullets([
        "**Editar** permite actualizar nombre, nombre de usuario y rol. No permite cambiar la contraseña.",
        "**Restablecer clave** define una nueva contraseña de al menos 8 caracteres. Comuníquela por un canal seguro y recomiende su cambio.",
        "El sistema no expone autoservicio de cambio de contraseña; todo restablecimiento pasa por el administrador de sistema.",
    ])
    m.h2("Habilitar y deshabilitar cuentas")
    m.p(
        "El botón **Deshabilitar** aplica una baja lógica: la cuenta deja de poder iniciar sesión, "
        "pero se conserva su historial y sus referencias. **Habilitar** reactiva el acceso."
    )
    m.bullets([
        "Deshabilite la cuenta el mismo día del término de la relación laboral o del cambio de funciones.",
        "No elimine cuentas: la baja lógica preserva la trazabilidad de la auditoría.",
        "Verifique que el usuario no tenga sesiones activas al momento de deshabilitar.",
    ])
    m.h2("Auditoría de cambios")
    m.p(
        "La pestaña **Auditoría** registra las operaciones sobre cuentas: creación, edición, "
        "restablecimiento de contraseña, habilitación y deshabilitación. Muestra quién realizó la "
        "acción, sobre qué usuario, el detalle y la fecha y hora."
    )
    m.p("La bitácora no almacena contraseñas ni sus valores anteriores. Es un registro de trazabilidad para auditorías internas.")
    m.h2("Buenas prácticas")
    m.bullets([
        "Aplique el principio de menor privilegio: asigne solo el rol necesario.",
        "Una cuenta por persona; nunca comparta credenciales ni use cuentas genéricas.",
        "Revise trimestralmente las cuentas activas y deshabilite las que no correspondan.",
        "Registre la solicitud de creación o cambio de rol por el canal institucional.",
        "No utilice la cuenta de administrador de sistema para tareas de negocio.",
    ])

    # ------------------------------------------------------------------ 14
    m.h1("Preguntas frecuentes")
    m.table(
        ["Pregunta", "Respuesta"],
        [
            ["¿Puedo usar el SGSI desde mi casa?", "Sí, si cuenta con acceso VPN o con la publicación institucional autorizada. El canal público `/reportar` no requiere sesión, pero su disponibilidad externa depende de la configuración de red del hospital."],
            ["Olvidé mi contraseña, ¿puedo recuperarla?", "No existe autoservicio. Solicite el restablecimiento al administrador de sistema por el canal institucional."],
            ["¿Por qué no veo la Ticketera?", "Porque solo el rol `encargado` tiene acceso. Si su cargo requiere ese acceso, solicite el cambio de rol."],
            ["¿Por qué no aparece el botón Nuevo control?", "La creación está reservada al encargado. Los demás roles de negocio tienen solo lectura."],
            ["¿Puedo eliminar un usuario?", "No. El sistema aplica baja lógica mediante **Deshabilitar** para conservar la trazabilidad."],
            ["¿El sistema envía el reporte a la ANCI?", "No. Calcula los plazos y registra el reporte, pero el envío oficial se realiza por el canal definido por el hospital."],
            ["¿Cuánto demora la importación CSV?", "Depende del número de filas; se procesa una por una. No cierre la ventana hasta ver el resultado."],
            ["¿Se puede consultar un ticket sin el código privado?", "No. El código del ticket no permite el seguimiento público; se requiere el código privado entregado al momento del envío."],
            ["¿El formulario público registra mi identidad?", "No. No se almacena nombre, IP ni user-agent. Aun así, evite incluir datos personales en la descripción."],
            ["¿Dónde veo la fecha límite de un incidente?", "En la columna **Plazo de reporte** del listado y en el detalle del incidente. La alerta temprana se muestra como referencia."],
        ],
        [5.2, 11.2],
        caption="Preguntas frecuentes",
        first_col_bold=True,
    )

    # ------------------------------------------------------------------ 15
    m.h1("Solución de problemas")
    m.p(
        "Antes de contactar a soporte, revise la siguiente tabla. Si el problema persiste, informe "
        "el mensaje exacto, la pantalla, la hora y el usuario afectado."
    )
    m.table(
        ["Síntoma", "Causa probable", "Acción recomendada"],
        [
            ["**Credenciales inválidas**", "Usuario o contraseña incorrectos, o cuenta deshabilitada.", "Verifique mayúsculas y Bloq Mayús; solicite restablecimiento o habilitación al administrador."],
            ["**Sesión expirada**", "Token vencido por inactividad.", "Vuelva a iniciar sesión; guarde los formularios antes de ausentarse."],
            ["**No tiene permisos para realizar esta acción**", "El rol no permite la operación.", "Consulte la matriz de permisos o solicite el rol adecuado."],
            ["La página queda en blanco", "Caché, extensión del navegador o sesión inválida.", "Recargue, pruebe en ventana privada y verifique la conexión; si persiste, informe a soporte."],
            ["No cargan los gráficos", "Falla de red o bloqueo de scripts.", "Recargue la página y revise la conexión; pruebe otro navegador."],
            ["La importación CSV no reconoce filas", "Encabezados distintos, separador incorrecto o codificación no UTF-8.", "Use la plantilla, guarde como CSV UTF-8 y revise las fechas."],
            ["No puedo subir un adjunto", "Formato no permitido o tamaño mayor a 10 MB.", "Use PDF, imagen, texto, correo, Word, Excel o CSV; reduzca el archivo."],
            ["El formulario público indica demasiadas solicitudes", "Límite de 5 reportes cada 10 minutos.", "Espere el periodo indicado y vuelva a intentar."],
            ["No llega la notificación por correo", "SMTP no configurado o correo en cuarentena.", "Verifique la bandeja interna y consulte a TI; el ticket no se pierde."],
            ["No puedo convertir el ticket", "Ticket cerrado o ya convertido.", "Revise el estado y el incidente asociado en el detalle."],
        ],
        [4.8, 5.2, 6.4],
        caption="Errores frecuentes y acciones recomendadas",
    )

    # ------------------------------------------------------------------ 16
    m.h1("Buenas prácticas de seguridad")
    m.p(
        "El SGSI es un sistema institucional: su valor depende de la calidad y la confidencialidad de "
        "la información registrada. Aplique las siguientes prácticas en la operación diaria."
    )
    m.h2("Acceso y credenciales")
    m.bullets([
        "Use una contraseña robusta y única; no la comparta ni la escriba en lugares visibles.",
        "Cierre la sesión al terminar y bloquee el equipo al ausentarse.",
        "No instale extensiones ni herramientas que capturen credenciales o contenido de la pantalla.",
        "Reporte de inmediato cualquier acceso sospechoso o pérdida de credenciales.",
    ])
    m.h2("Datos y evidencias")
    m.bullets([
        "Registre solo la información necesaria; evite datos clínicos o personales innecesarios.",
        "Adjunte evidencias vigentes y con nombres comprensibles.",
        "No descargue evidencias a equipos personales ni las comparta por canales no autorizados.",
        "Mantenga la trazabilidad: no borre registros que aún puedan ser auditados.",
    ])
    m.h2("Incidentes y tickets")
    m.bullets([
        "Priorice los incidentes con plazos legales próximos a vencer.",
        "Documente las decisiones y las acciones en las notas internas.",
        "Use el canal público para denuncias y reportes; no lo utilice para consultas operativas.",
        "Respete la confidencialidad del denunciante y del contenido del ticket.",
    ])
    m.callout(
        "Ante una duda de seguridad:",
        "privilegie la contención y el resguardo de la evidencia. Registre el hecho en el SGSI y "
        "consulte al Encargado de Ciberseguridad antes de tomar acciones que puedan destruir "
        "información necesaria para la investigación.",
        "warning",
    )

    # ------------------------------------------------------------------ 17
    m.h1("Glosario")
    m.table(
        ["Término", "Definición"],
        [
            ["SGSI", "Sistema de Gestión de Seguridad de la Información."],
            ["GRC", "Gobierno, riesgo y cumplimiento (Governance, Risk and Compliance)."],
            ["ISO/IEC 27001", "Norma internacional para establecer, implementar y mejorar un SGSI."],
            ["Anexo A", "Catálogo de controles de referencia de ISO/IEC 27001:2022."],
            ["Control", "Medida organizacional, humana, física o tecnológica que reduce el riesgo."],
            ["Madurez", "Grado de avance y gestión continua de un control o del SGSI."],
            ["Evidencia", "Registro o documento que demuestra que un control existe y opera."],
            ["Incidente", "Evento que afecta o puede afectar la confidencialidad, integridad o disponibilidad de la información."],
            ["ANCI", "Agencia Nacional de Ciberseguridad de Chile."],
            ["Ley N.º 21.663", "Ley Marco de Ciberseguridad e Infraestructura Crítica de la Información."],
            ["Alerta temprana", "Aviso inicial a la autoridad dentro de las primeras 3 horas desde la detección."],
            ["Ticket", "Reporte o denuncia recibido por el canal público y gestionado en la Ticketera."],
            ["Denuncia", "Comunicación de un hecho que podría constituir una infracción o conducta indebida."],
            ["RBAC", "Control de acceso basado en roles."],
            ["JWT", "Token firmado que mantiene la sesión autenticada."],
            ["CSV", "Archivo de texto separado por comas, compatible con planillas de cálculo."],
            ["SMTP", "Protocolo de envío de correo electrónico."],
            ["SPA", "Aplicación web de una sola página, ejecutada en el navegador."],
        ],
        [3.8, 12.6],
        caption="Glosario de términos",
        first_col_bold=True,
    )

    # ------------------------------------------------------------------ 18
    m.h1("Soporte")
    m.p(
        "Para resolver dudas o incidentes de uso, utilice los canales institucionales definidos por "
        "el hospital. Identifique primero el tipo de solicitud para dirigirla al responsable "
        "correcto."
    )
    m.table(
        ["Tipo de solicitud", "Responsable", "Canal sugerido"],
        [
            ["Acceso, contraseña o cuenta deshabilitada", "Administrador de Sistema", "Mesa de ayuda institucional o solicitud formal a TI."],
            ["Cambio de rol o permisos", "Encargado de Ciberseguridad", "Solicitud formal según el procedimiento interno."],
            ["Error funcional o dato incorrecto", "Referente Técnico / soporte TI", "Mesa de ayuda, indicando pantalla, usuario y mensaje."],
            ["Incidente de ciberseguridad en curso", "Encargado de Ciberseguridad", "Canal público `/reportar` y canal telefónico institucional."],
            ["Disponibilidad, lentitud o caída", "Soporte TI / infraestructura", "Mesa de ayuda con hora y alcance del problema."],
            ["Consulta sobre plazos legales o ANCI", "Encargado de Ciberseguridad", "Canal institucional definido para cumplimiento."],
        ],
        [5.4, 4.8, 6.2],
        caption="Canales de soporte por tipo de solicitud",
    )
    m.p(
        "Al contactar a soporte, incluya: nombre y rol, módulo y pantalla, acción realizada, mensaje "
        "de error exacto, hora del incidente y, si es posible, una captura de pantalla sin datos "
        "sensibles."
    )
    m.callout(
        "Recuerde:",
        "nunca envíe contraseñas ni datos de pacientes por correo o mensajería. El equipo de soporte "
        "no necesita su clave para ayudarlo.",
        "info",
    )
    m.p(
        "Este manual se mantiene bajo control de versiones. Las sugerencias de mejora deben "
        "canalizarse al Encargado de Ciberseguridad para su evaluación en la próxima revisión.",
        size=9,
        color=None,
    )

    return m


if __name__ == "__main__":
    build_manual(DOCX, PDF, build)
