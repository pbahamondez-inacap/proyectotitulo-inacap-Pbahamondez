"""Asistente de apoyo del formulario de reporte anónimo.

Ayuda al denunciante a (1) categorizar el hecho y (2) estimar la severidad percibida
(baja / media / alta / crítica). Es una orientación: la decisión final es siempre de quien reporta
y el equipo de ciberseguridad vuelve a evaluar el caso.

Proveedores (SGSI_CHATBOT_PROVIDER):
- ``local`` (por defecto): motor de reglas determinista que corre en el propio servidor. Ningún texto
  sale de la institución, lo que resguarda el anonimato.
- ``llm``: cualquier API compatible con *chat completions* de OpenAI (OpenAI, Azure OpenAI, Ollama,
  vLLM, etc.). Antes de enviar el texto se enmascaran correos, RUT, teléfonos e IP. Si el servicio falla,
  se vuelve automáticamente al motor local.

Anonimato: el asistente es *stateless*; la conversación la conserva el navegador, no se persiste ni se
registra en logs.
"""
import json
import re
import unicodedata
import urllib.request
from typing import Optional

from . import config
from .models import CategoriaTicket, Severidad
from .tickets_service import CATEGORIA_LABELS, SEVERIDAD_LABELS

MAX_PREGUNTAS = 4
MIN_CARACTERES = 15

# ---------- Reglas de categorización ----------
# Palabras clave (sin tildes, minúsculas) con su peso. Las claves compuestas suman más.
PALABRAS_CATEGORIA: dict[CategoriaTicket, dict[str, int]] = {
    CategoriaTicket.phishing: {
        "phishing": 4, "correo sospechoso": 4, "correo falso": 3, "enlace": 2, "link": 2, "adjunto sospechoso": 3,
        "suplantacion": 3, "me piden la contrasena": 4, "piden mi contrasena": 4, "correo": 1, "mensaje sospechoso": 3,
        "estafa": 3, "fraude": 2, "sms": 1, "whatsapp": 1, "banco": 1, "hacerse pasar": 3, "premio": 2,
    },
    CategoriaTicket.malware_ransomware: {
        "ransomware": 5, "malware": 5, "virus": 4, "troyano": 4, "cifrado": 3, "cifraron": 4, "encriptado": 3,
        "rescate": 4, "bitcoin": 3, "antivirus": 2, "archivos bloqueados": 4, "no puedo abrir mis archivos": 4,
        "extension rara": 2, "ejecuto un archivo": 2, "software malicioso": 4,
    },
    CategoriaTicket.acceso_no_autorizado: {
        "acceso no autorizado": 5, "hackeo": 4, "hackearon": 4, "hackeado": 4, "intruso": 4, "cuenta comprometida": 5,
        "alguien ingreso": 4, "inicio de sesion": 2, "sesion iniciada": 2, "contrasena": 2, "credenciales": 2,
        "uso mi usuario": 3, "uso mi cuenta": 3, "cuenta ajena": 3, "usuario de otra persona": 3, "robaron mi contrasena": 4,
        "me cambiaron la contrasena": 4, "ingreso indebido": 4,
    },
    CategoriaTicket.fuga_de_informacion: {
        "fuga": 5, "filtracion": 5, "filtraron": 5, "filtrada": 4, "se publico": 3, "publicaron": 3, "expuesta": 3,
        "expuestos": 3, "datos expuestos": 4, "enviado por error": 3, "correo equivocado": 3, "compartio informacion": 3,
        "divulgo": 4, "divulgacion": 4, "pen drive": 2, "pendrive": 2, "nube personal": 3, "google drive": 2,
    },
    CategoriaTicket.uso_indebido_de_datos: {
        "uso indebido": 5, "ficha clinica": 3, "revisaron la ficha": 4, "curiosear": 4, "sin autorizacion": 3,
        "consulto datos": 3, "datos de pacientes": 3, "datos personales": 3, "copia de datos": 3, "vendio datos": 5,
        "acceso a fichas": 3, "mirando la ficha": 4, "privacidad": 2, "confidencial": 1,
    },
    CategoriaTicket.falla_o_caida_de_servicio: {
        "caida": 4, "se cayo": 4, "no funciona": 3, "no responde": 3, "sin servicio": 4, "lento": 2, "lentitud": 2,
        "intermitente": 3, "sistema caido": 5, "no hay red": 4, "sin internet": 3, "sin conexion": 3, "fuera de linea": 3,
        "error": 1, "falla": 3, "se bloqueo": 2, "servidor": 1, "corte": 2,
    },
    CategoriaTicket.perdida_robo_de_equipo: {
        "robo": 4, "robaron": 4, "perdi": 3, "perdida": 3, "extravio": 4, "extraviado": 4, "notebook": 2, "laptop": 2,
        "computador": 1, "celular": 2, "tablet": 2, "pendrive perdido": 4, "equipo perdido": 5, "equipo robado": 5,
        "me robaron": 5, "dispositivo": 1, "credencial de acceso perdida": 3,
    },
    CategoriaTicket.incumplimiento_de_politicas: {
        "incumplimiento": 4, "politica": 3, "politicas": 3, "norma": 2, "procedimiento": 2, "no respeta": 3,
        "sin autorizacion": 1, "instalo software": 3, "software no autorizado": 4, "comparte su clave": 4,
        "comparten clave": 4, "contrasena en un papel": 4, "puerta abierta": 2, "pantalla desbloqueada": 3,
        "usb": 1, "buenas practicas": 2, "conducta": 2,
    },
}

# ---------- Factores de severidad ----------
BASE_CATEGORIA: dict[CategoriaTicket, int] = {
    CategoriaTicket.phishing: 1,
    CategoriaTicket.malware_ransomware: 3,
    CategoriaTicket.acceso_no_autorizado: 2,
    CategoriaTicket.fuga_de_informacion: 3,
    CategoriaTicket.uso_indebido_de_datos: 2,
    CategoriaTicket.falla_o_caida_de_servicio: 2,
    CategoriaTicket.perdida_robo_de_equipo: 2,
    CategoriaTicket.incumplimiento_de_politicas: 1,
    CategoriaTicket.otros: 1,
}

FACTORES: dict[str, dict] = {
    "datos_pacientes": {
        "pregunta": "¿El hecho involucra datos de pacientes o información clínica o personal sensible?",
        "motivo": "involucra datos de pacientes o información sensible",
        "palabras": ["paciente", "ficha clinica", "datos clinicos", "historia clinica", "datos personales", "rut", "diagnostico"],
        "categorias": None,
    },
    "servicio_critico": {
        "pregunta": "¿Se afecta un servicio asistencial o un sistema crítico (ficha clínica, urgencia, laboratorio, red del hospital)?",
        "motivo": "afecta un servicio asistencial o sistema crítico",
        "palabras": ["urgencia", "pabellon", "laboratorio", "ficha clinica electronica", "sistema critico", "uci", "red del hospital", "todo el hospital", "sin sistema"],
        "categorias": None,
    },
    "en_curso": {
        "pregunta": "¿El hecho sigue ocurriendo o todavía no ha sido contenido?",
        "motivo": "el hecho sigue en curso o no está contenido",
        "palabras": ["sigue ocurriendo", "sigue pasando", "continua", "todavia", "aun no", "en este momento", "ahora mismo", "esta ocurriendo"],
        "categorias": None,
    },
    "alcance_multiple": {
        "pregunta": "¿Afecta a más de una persona, equipo o unidad del hospital?",
        "motivo": "afecta a varias personas, equipos o unidades",
        "palabras": ["varios", "varias", "muchos", "muchas", "todos", "todas", "toda el area", "otros equipos", "otros funcionarios", "mas de un"],
        "categorias": None,
    },
    "credenciales": {
        "pregunta": "¿Ingresaste tus credenciales, abriste un archivo o hiciste clic en un enlace sospechoso?",
        "motivo": "hubo interacción con el contenido sospechoso (credenciales, archivo o enlace)",
        "palabras": ["ingrese mi contrasena", "entregue mi", "hice clic", "hice click", "abri el archivo", "abri el adjunto", "pinche", "descargue"],
        "categorias": {
            CategoriaTicket.phishing,
            CategoriaTicket.malware_ransomware,
            CategoriaTicket.acceso_no_autorizado,
        },
    },
}
ORDEN_PREGUNTAS = ["datos_pacientes", "servicio_critico", "en_curso", "alcance_multiple", "credenciales"]

OPCIONES_RESPUESTA = ["Sí", "No", "No lo sé"]
SEVERIDAD_ORDEN = [Severidad.baja, Severidad.media, Severidad.alta, Severidad.critica]


def _normalizar(texto: str) -> str:
    sin_tildes = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in sin_tildes if not unicodedata.combining(c))


def _contiene(texto: str, palabra: str) -> bool:
    return re.search(rf"(?<![a-z0-9]){re.escape(palabra)}", texto) is not None


def _interpretar_respuesta(texto: str) -> Optional[bool]:
    """Sí -> True, No -> False, 'no sé'/otra cosa -> None."""
    t = _normalizar(texto).strip(" .,!¡?¿")
    if t in ("si", "sí", "yes", "claro", "correcto", "asi es") or t.startswith("si,") or t.startswith("si "):
        return True
    if re.match(r"^no( lo)? se\b|^no estoy segur|^nose\b|^ni idea|^no lo tengo claro", t):
        return None
    if t == "no" or t.startswith("no,") or t.startswith("no "):
        return False
    return None


def clasificar_categoria(texto: str) -> tuple[CategoriaTicket, str, list[tuple[CategoriaTicket, int]]]:
    """Devuelve (categoría, confianza, ranking). Sin coincidencias: 'otros' con confianza baja."""
    norm = _normalizar(texto)
    puntajes = {
        cat: sum(peso for palabra, peso in palabras.items() if _contiene(norm, palabra))
        for cat, palabras in PALABRAS_CATEGORIA.items()
    }
    ranking = sorted(((c, p) for c, p in puntajes.items() if p > 0), key=lambda x: -x[1])
    if not ranking:
        return CategoriaTicket.otros, "baja", []
    mejor, puntaje = ranking[0]
    segundo = ranking[1][1] if len(ranking) > 1 else 0
    if puntaje >= 6 and puntaje >= segundo * 1.5:
        confianza = "alta"
    elif puntaje >= 3 and puntaje > segundo:
        confianza = "media"
    else:
        confianza = "baja"
    return mejor, confianza, ranking


def calcular_severidad(
    categoria: CategoriaTicket, factores: dict[str, Optional[bool]]
) -> tuple[Severidad, list[str]]:
    puntaje = BASE_CATEGORIA[categoria]
    motivos = [f"la categoría «{CATEGORIA_LABELS[categoria]}» tiene un riesgo base {'alto' if puntaje >= 3 else 'moderado' if puntaje == 2 else 'bajo'}"]
    for clave in ORDEN_PREGUNTAS:
        if factores.get(clave) is True:
            puntaje += 1
            motivos.append(FACTORES[clave]["motivo"])
    if puntaje <= 1:
        sev = Severidad.baja
    elif puntaje == 2:
        sev = Severidad.media
    elif puntaje <= 4:
        sev = Severidad.alta
    else:
        sev = Severidad.critica
    return sev, motivos


def _factores_desde_conversacion(descripcion: str, mensajes: list[dict]) -> tuple[dict[str, Optional[bool]], set[str], str]:
    """Combina palabras clave del relato con las respuestas guiadas. Devuelve (factores, preguntadas, texto_libre)."""
    libres = [descripcion] if descripcion.strip() else []
    factores: dict[str, Optional[bool]] = {}
    preguntadas: set[str] = set()
    for m in mensajes:
        if m["rol"] != "usuario":
            continue
        pid = m.get("pregunta_id")
        if pid in FACTORES:
            preguntadas.add(pid)
            factores[pid] = _interpretar_respuesta(m["contenido"])
            if len(m["contenido"].strip()) > 12:
                libres.append(m["contenido"])  # la respuesta puede aportar más contexto para la categoría
        else:
            libres.append(m["contenido"])
    texto = "\n".join(libres)
    norm = _normalizar(texto)
    for clave, cfg in FACTORES.items():
        if clave in preguntadas:
            continue  # la respuesta explícita del usuario manda sobre las palabras clave
        if any(_contiene(norm, p) for p in cfg["palabras"]):
            factores[clave] = True
    return factores, preguntadas, texto


def _siguiente_pregunta(categoria: CategoriaTicket, factores: dict, preguntadas: set[str]) -> Optional[str]:
    if len(preguntadas) >= MAX_PREGUNTAS:
        return None
    for clave in ORDEN_PREGUNTAS:
        cfg = FACTORES[clave]
        if clave in preguntadas or factores.get(clave) is True:
            continue
        if cfg["categorias"] is not None and categoria not in cfg["categorias"]:
            continue
        return clave
    return None


def _sugerencia(categoria, confianza, ranking, severidad, motivos) -> dict:
    return {
        "categoria": categoria.value,
        "categoria_label": CATEGORIA_LABELS[categoria],
        "severidad": severidad.value,
        "severidad_label": SEVERIDAD_LABELS[severidad],
        "confianza": confianza,
        "motivos": motivos,
        "alternativas": [
            {"categoria": c.value, "categoria_label": CATEGORIA_LABELS[c]}
            for c, _ in ranking[1:3]
        ],
    }


def _responder_local(descripcion: str, mensajes: list[dict]) -> dict:
    factores, preguntadas, texto = _factores_desde_conversacion(descripcion, mensajes)
    if len(texto.strip()) < MIN_CARACTERES:
        return {
            "respuesta": "Hola, soy el asistente de apoyo. Cuéntame con tus palabras qué ocurrió (qué viste, en qué sistema o área, "
                         "cuándo) y te ayudaré a elegir la categoría y la severidad. No incluyas tu nombre ni contraseñas.",
            "pregunta_id": None,
            "opciones": [],
            "sugerencia": None,
            "completo": False,
            "proveedor": "local",
        }
    categoria, confianza, ranking = clasificar_categoria(texto)
    siguiente = _siguiente_pregunta(categoria, factores, preguntadas)
    severidad, motivos = calcular_severidad(categoria, factores)
    sugerencia = _sugerencia(categoria, confianza, ranking, severidad, motivos)

    if siguiente:
        respuesta = FACTORES[siguiente]["pregunta"]
        if not preguntadas:
            respuesta = (
                f"Por lo que describes, podría tratarse de «{CATEGORIA_LABELS[categoria]}». "
                f"Para estimar la severidad necesito algunos datos. {respuesta}"
            )
        return {
            "respuesta": respuesta,
            "pregunta_id": siguiente,
            "opciones": OPCIONES_RESPUESTA,
            "sugerencia": sugerencia,
            "completo": False,
            "proveedor": "local",
        }

    aviso = ""
    if confianza == "baja":
        aviso = " No estoy seguro de la categoría; si ninguna calza, elige «Otros» y descríbela."
    respuesta = (
        f"Con la información disponible sugiero la categoría «{CATEGORIA_LABELS[categoria]}» y severidad "
        f"{SEVERIDAD_LABELS[severidad].lower()}.{aviso} Puedes aplicar la sugerencia al formulario o ajustarla: "
        "la decisión final es tuya y el equipo de ciberseguridad revisará el caso."
    )
    return {
        "respuesta": respuesta,
        "pregunta_id": None,
        "opciones": [],
        "sugerencia": sugerencia,
        "completo": True,
        "proveedor": "local",
    }


# ---------- Proveedor LLM (opcional) ----------
_PATRONES_PII = [
    (re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+"), "[correo]"),
    (re.compile(r"\b\d{1,2}\.?\d{3}\.?\d{3}-?[\dkK]\b"), "[rut]"),
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"), "[ip]"),
    (re.compile(r"(?<!\w)\+?\d[\d\s-]{7,}\d"), "[telefono]"),
]


def enmascarar(texto: str) -> str:
    for patron, reemplazo in _PATRONES_PII:
        texto = patron.sub(reemplazo, texto)
    return texto


_SISTEMA_LLM = (
    "Eres el asistente de un formulario anónimo de reporte de incidentes de ciberseguridad y denuncias de un hospital "
    "chileno. Ayudas a la persona a (1) elegir la categoría y (2) estimar la severidad percibida. No pidas datos que la "
    "identifiquen. Responde SOLO un JSON con las claves: categoria (una de {categorias}), severidad (baja|media|alta|critica), "
    "respuesta (máx. 60 palabras, en español, tono empático), pregunta (string opcional con UNA pregunta breve si falta "
    "información clave para la severidad, o null), motivos (lista de máx. 3 frases cortas)."
)


def _responder_llm(descripcion: str, mensajes: list[dict]) -> dict:
    sistema = _SISTEMA_LLM.format(categorias="|".join(c.value for c in CategoriaTicket))
    conversacion = [{"role": "system", "content": sistema}]
    if descripcion.strip():
        conversacion.append({"role": "user", "content": "Relato del hecho: " + enmascarar(descripcion)})
    for m in mensajes[-12:]:
        conversacion.append(
            {"role": "user" if m["rol"] == "usuario" else "assistant", "content": enmascarar(m["contenido"])}
        )
    payload = json.dumps({
        "model": config.CHATBOT_LLM_MODEL,
        "messages": conversacion,
        "temperature": 0.2,
        "response_format": {"type": "json_object"},
    }).encode()
    req = urllib.request.Request(
        f"{config.CHATBOT_LLM_BASE_URL}/chat/completions",
        data=payload,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {config.CHATBOT_LLM_API_KEY}"},
    )
    with urllib.request.urlopen(req, timeout=config.CHATBOT_LLM_TIMEOUT) as resp:  # noqa: S310 (URL configurada por el administrador)
        data = json.loads(resp.read())
    contenido = json.loads(data["choices"][0]["message"]["content"])
    categoria = CategoriaTicket(contenido["categoria"])
    severidad = Severidad(contenido["severidad"])
    motivos = [str(x)[:200] for x in (contenido.get("motivos") or [])][:3]
    pregunta = (contenido.get("pregunta") or "").strip()[:300] or None
    respuesta = str(contenido["respuesta"]).strip()[:800]
    if pregunta:
        respuesta = f"{respuesta} {pregunta}"
    return {
        "respuesta": respuesta,
        "pregunta_id": None,
        "opciones": [],
        "sugerencia": _sugerencia(categoria, "media", [(categoria, 1)], severidad, motivos),
        "completo": pregunta is None,
        "proveedor": "llm",
    }


def responder(descripcion: str, mensajes: list[dict]) -> dict:
    usar_llm = (
        config.CHATBOT_PROVIDER == "llm"
        and config.CHATBOT_LLM_API_KEY
        and len((descripcion + " ".join(m["contenido"] for m in mensajes if m["rol"] == "usuario")).strip()) >= MIN_CARACTERES
    )
    if usar_llm:
        try:
            return _responder_llm(descripcion, mensajes)
        except Exception:  # noqa: BLE001 - cualquier falla del proveedor externo cae al motor local
            pass
    return _responder_local(descripcion, mensajes)
