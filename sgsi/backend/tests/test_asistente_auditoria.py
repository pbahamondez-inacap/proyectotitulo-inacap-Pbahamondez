"""Asistente del formulario público (CP-39..CP-42) y auditoría de tickets (CP-43..CP-47)."""
import urllib.request

from app import asistente, config, ratelimit
from app.database import SessionLocal
from app.models import Ticket, TicketAuditoria
from sqlalchemy import update

URL = "/api/public/tickets/asistente"


def _chat(client, descripcion, mensajes=None):
    r = client.post(URL, json={"descripcion": descripcion, "mensajes": mensajes or []})
    assert r.status_code == 200, r.text
    return r.json()


def _ticket_id(client, auth, codigo):
    return next(t["id"] for t in client.get("/api/tickets", headers=auth("encargado")).json() if t["codigo"] == codigo)


# ---------- Asistente ----------
def test_asistente_pide_mas_detalle_si_el_relato_es_corto(client):
    d = _chat(client, "hola")
    assert d["sugerencia"] is None and d["completo"] is False and d["pregunta_id"] is None


def test_asistente_sugiere_categoria_y_pregunta_factores(client):
    d = _chat(client, "Recibí un correo sospechoso con un enlace que me pide la contraseña institucional")
    assert d["sugerencia"]["categoria"] == "phishing"
    assert d["pregunta_id"] and d["opciones"] == ["Sí", "No", "No lo sé"]
    assert d["completo"] is False and d["proveedor"] == "local"


def test_asistente_severidad_sube_con_las_respuestas(client):
    relato = "Un ransomware cifró los archivos del computador y piden rescate en bitcoin"
    mensajes, ultimo = [], None
    for _ in range(6):
        ultimo = _chat(client, relato, mensajes)
        if ultimo["completo"]:
            break
        mensajes.append({"rol": "asistente", "contenido": ultimo["respuesta"]})
        mensajes.append({"rol": "usuario", "contenido": "Sí", "pregunta_id": ultimo["pregunta_id"]})
    assert ultimo["completo"] is True
    s = ultimo["sugerencia"]
    assert s["categoria"] == "malware_ransomware" and s["severidad"] == "critica"
    assert any("pacientes" in m or "crítico" in m for m in s["motivos"])


def test_asistente_respuestas_negativas_bajan_la_severidad(client):
    relato = "Me llegó un correo sospechoso con un enlace de phishing"
    mensajes = []
    for _ in range(6):
        d = _chat(client, relato, mensajes)
        if d["completo"]:
            break
        mensajes.append({"rol": "usuario", "contenido": "No", "pregunta_id": d["pregunta_id"]})
    assert d["sugerencia"]["categoria"] == "phishing" and d["sugerencia"]["severidad"] == "baja"


def test_asistente_sin_coincidencias_sugiere_otros(client):
    d = _chat(client, "Pasó algo raro que no sé explicar bien con mis palabras")
    assert d["sugerencia"]["categoria"] == "otros" and d["sugerencia"]["confianza"] == "baja"


def test_asistente_no_persiste_ni_registra(client, caplog):
    antes = SessionLocal().query(Ticket).count()
    with caplog.at_level("DEBUG"):
        _chat(client, "Texto secreto-xyz sobre un correo de phishing con enlace")
    assert "secreto-xyz" not in caplog.text
    assert SessionLocal().query(Ticket).count() == antes


def test_asistente_valida_entrada_y_rate_limit(client):
    assert client.post(URL, json={"descripcion": "x", "mensajes": [{"rol": "otro", "contenido": "a"}]}).status_code == 422
    ratelimit.assistant_limiter.reset()
    limite = ratelimit.assistant_limiter.limit
    ratelimit.assistant_limiter.limit = 2
    try:
        codigos = [client.post(URL, json={"descripcion": "hola"}).status_code for _ in range(3)]
    finally:
        ratelimit.assistant_limiter.limit = limite
        ratelimit.assistant_limiter.reset()
    assert codigos == [200, 200, 429]


def test_enmascarar_datos_personales():
    t = asistente.enmascarar("Soy ana@hospital.cl, RUT 12.345.678-5, fono +56 9 1234 5678, ip 10.0.0.5")
    assert "ana@" not in t and "12.345.678" not in t and "1234 5678" not in t and "10.0.0.5" not in t


def test_proveedor_llm_con_fallback_local(client, monkeypatch):
    monkeypatch.setattr(config, "CHATBOT_PROVIDER", "llm")
    monkeypatch.setattr(config, "CHATBOT_LLM_API_KEY", "clave-de-prueba")
    enviados = []

    class _Resp:
        def __init__(self, cuerpo):
            self.cuerpo = cuerpo

        def read(self):
            return self.cuerpo

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    import json

    def falso_ok(req, timeout=0):
        enviados.append(json.loads(req.data))
        contenido = {"categoria": "fuga_de_informacion", "severidad": "alta", "respuesta": "Entiendo.", "pregunta": None, "motivos": ["a"]}
        return _Resp(json.dumps({"choices": [{"message": {"content": json.dumps(contenido)}}]}).encode())

    monkeypatch.setattr(urllib.request, "urlopen", falso_ok)
    d = _chat(client, "Enviaron la lista de pacientes a un correo externo, contacto ana@hospital.cl")
    assert d["proveedor"] == "llm" and d["sugerencia"]["severidad"] == "alta"
    assert "ana@hospital.cl" not in json.dumps(enviados)

    def falso_error(req, timeout=0):
        raise OSError("sin red")

    monkeypatch.setattr(urllib.request, "urlopen", falso_error)
    assert _chat(client, "Enviaron la lista de pacientes a un correo externo")["proveedor"] == "local"


# ---------- Auditoría ----------
def _auditoria(client, auth, tid):
    r = client.get(f"/api/tickets/{tid}/auditoria", headers=auth("encargado"))
    assert r.status_code == 200, r.text
    return r.json()


def test_creacion_registra_evento_sin_identidad(client, auth, crear_ticket_publico):
    codigo = crear_ticket_publico(asistente_categoria="malware_ransomware", asistente_severidad="critica").json()["codigo"]
    d = _auditoria(client, auth, _ticket_id(client, auth, codigo))
    assert d["integridad_ok"] is True
    eventos = {e["evento"]: e for e in d["eventos"]}
    assert set(eventos) == {"ticket_creado", "asistente_utilizado"}
    assert eventos["ticket_creado"]["actor_tipo"] == "denunciante" and eventos["ticket_creado"]["actor_username"] is None
    assert "modificada" in eventos["asistente_utilizado"]["detalle"]
    assert eventos["ticket_creado"]["visible_denunciante"] is True
    assert eventos["asistente_utilizado"]["visible_denunciante"] is False


def test_sin_asistente_no_hay_evento_de_asistente(client, auth, crear_ticket_publico):
    codigo = crear_ticket_publico().json()["codigo"]
    eventos = _auditoria(client, auth, _ticket_id(client, auth, codigo))["eventos"]
    assert [e["evento"] for e in eventos] == ["ticket_creado"]


def test_acciones_del_equipo_quedan_auditadas(client, auth, crear_ticket_publico):
    codigo = crear_ticket_publico().json()["codigo"]
    h = auth("encargado")
    tid = _ticket_id(client, auth, codigo)
    client.get(f"/api/tickets/{tid}", headers=h)
    client.patch(f"/api/tickets/{tid}/estado", json={"estado": "en_analisis", "notas_internas": "revisando"}, headers=h)
    client.post(f"/api/tickets/{tid}/convertir-incidente", json={}, headers=h)
    d = _auditoria(client, auth, tid)
    nombres = [e["evento"] for e in d["eventos"]]
    assert nombres == ["ticket_creado", "ticket_consultado", "estado_cambiado", "notas_actualizadas", "convertido_a_incidente"]
    assert d["integridad_ok"] is True
    assert all(e["actor_username"] == "miguel.godoy" for e in d["eventos"][1:])
    assert "revisando" not in str(d)  # las notas no se copian a la bitácora


def test_descarga_de_adjunto_auditada(client, auth, crear_ticket_publico):
    codigo = crear_ticket_publico(files=[("archivos", ("a.txt", b"hola", "text/plain"))]).json()["codigo"]
    h = auth("encargado")
    tid = _ticket_id(client, auth, codigo)
    adjunto = client.get(f"/api/tickets/{tid}", headers=h).json()["adjuntos"][0]
    assert client.get(f"/api/tickets/{tid}/adjuntos/{adjunto['id']}", headers=h).status_code == 200
    assert "adjunto_descargado" in [e["evento"] for e in _auditoria(client, auth, tid)["eventos"]]


def test_denunciante_ve_linea_de_tiempo_publica(client, auth, crear_ticket_publico):
    d = crear_ticket_publico(asistente_severidad="alta").json()
    tid = _ticket_id(client, auth, d["codigo"])
    client.patch(f"/api/tickets/{tid}/estado", json={"estado": "en_analisis"}, headers=auth("encargado"))
    r = client.get(f"/api/public/tickets/{d['codigo_seguimiento']}")
    historial = r.json()["historial"]
    assert [h["descripcion"] for h in historial] == [
        "Reporte recibido por el equipo de ciberseguridad.",
        "Estado actualizado a «En análisis».",
    ]
    assert "asistente" not in str(historial).lower() and "miguel" not in str(historial).lower()


def test_consulta_de_seguimiento_se_audita_una_vez_por_ventana(client, auth, crear_ticket_publico):
    d = crear_ticket_publico().json()
    for _ in range(3):
        assert client.get(f"/api/public/tickets/{d['codigo_seguimiento']}").status_code == 200
    eventos = _auditoria(client, auth, _ticket_id(client, auth, d["codigo"]))["eventos"]
    consultas = [e for e in eventos if e["evento"] == "seguimiento_consultado"]
    assert len(consultas) == 1 and consultas[0]["actor_tipo"] == "denunciante" and consultas[0]["actor_username"] is None


def test_auditoria_solo_encargado(client, auth, crear_ticket_publico):
    codigo = crear_ticket_publico().json()["codigo"]
    tid = _ticket_id(client, auth, codigo)
    assert client.get(f"/api/tickets/{tid}/auditoria").status_code == 401
    for rol in ("admin_sistema", "director", "admin_contratos", "referente_tecnico"):
        assert client.get(f"/api/tickets/{tid}/auditoria", headers=auth(rol)).status_code == 403


def test_alteracion_de_la_bitacora_se_detecta(client, auth, crear_ticket_publico):
    codigo = crear_ticket_publico().json()["codigo"]
    tid = _ticket_id(client, auth, codigo)
    client.patch(f"/api/tickets/{tid}/estado", json={"estado": "en_analisis"}, headers=auth("encargado"))
    db = SessionLocal()
    try:
        primero = db.query(TicketAuditoria).filter_by(ticket_id=tid).order_by(TicketAuditoria.id).first()
        db.execute(update(TicketAuditoria).where(TicketAuditoria.id == primero.id).values(detalle="manipulado"))
        db.commit()
    finally:
        db.close()
    assert _auditoria(client, auth, tid)["integridad_ok"] is False


def test_bitacora_sin_columnas_de_identidad():
    columnas = {c.name for c in TicketAuditoria.__table__.columns}
    assert not (columnas & {"ip", "ip_origen", "user_agent", "denunciante_id", "autor"})
    fks = [fk.target_fullname for c in TicketAuditoria.__table__.columns for fk in c.foreign_keys]
    assert sorted(fks) == ["tickets.id", "usuarios.id"]  # usuarios.id solo para el funcionario del equipo
