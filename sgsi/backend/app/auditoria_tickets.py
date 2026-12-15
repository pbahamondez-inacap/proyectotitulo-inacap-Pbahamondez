"""Auditoría de tickets: seguimiento interno del caso sin comprometer la identidad del denunciante.

- Solo se registra *qué* pasó, *cuándo* y *qué funcionario del equipo* lo hizo. Del denunciante no se guarda
  nada (ni IP ni user-agent): su única "huella" es el propio ticket y su código de seguimiento.
- Cada evento encadena un HMAC (clave del servidor) con el evento anterior del mismo ticket; ``verificar``
  detecta ediciones o eliminaciones intermedias hechas después directamente en la base de datos.
- Los eventos con ``detalle_publico`` forman la línea de tiempo que ve el denunciante en la consulta de seguimiento.
"""
import hashlib
import hmac
from datetime import timedelta
from typing import Optional

from sqlalchemy.orm import Session

from .config import SECRET_KEY
from .models import Ticket, TicketAuditoria, Usuario
from .utils import now_naive

TICKET_CREADO = "ticket_creado"
ASISTENTE_UTILIZADO = "asistente_utilizado"
ESTADO_CAMBIADO = "estado_cambiado"
NOTAS_ACTUALIZADAS = "notas_actualizadas"
CONVERTIDO_A_INCIDENTE = "convertido_a_incidente"
TICKET_CONSULTADO = "ticket_consultado"
ADJUNTO_DESCARGADO = "adjunto_descargado"
SEGUIMIENTO_CONSULTADO = "seguimiento_consultado"

EVENTO_LABELS = {
    TICKET_CREADO: "Ticket creado",
    ASISTENTE_UTILIZADO: "Asistente utilizado en el formulario",
    ESTADO_CAMBIADO: "Cambio de estado",
    NOTAS_ACTUALIZADAS: "Notas internas actualizadas",
    CONVERTIDO_A_INCIDENTE: "Convertido en incidente",
    TICKET_CONSULTADO: "Detalle consultado por el equipo",
    ADJUNTO_DESCARGADO: "Adjunto descargado",
    SEGUIMIENTO_CONSULTADO: "Denunciante consultó el seguimiento",
}

# Las consultas de lectura repetidas del mismo actor dentro de la ventana se registran una sola vez
EVENTOS_DE_LECTURA = {TICKET_CONSULTADO, SEGUIMIENTO_CONSULTADO}
VENTANA_CONSULTAS = timedelta(minutes=10)


def _firmar(prev: str, ticket_codigo: str, evento: str, actor: str, detalle: str, publico: Optional[str], ts) -> str:
    mensaje = "|".join([prev, ticket_codigo, evento, actor, detalle, publico or "", ts.isoformat()])
    return hmac.new(SECRET_KEY.encode(), mensaje.encode(), hashlib.sha256).hexdigest()


def registrar(
    db: Session,
    ticket: Ticket,
    evento: str,
    detalle: str = "",
    *,
    actor: Optional[Usuario] = None,
    actor_tipo: Optional[str] = None,
    publico: Optional[str] = None,
) -> Optional[TicketAuditoria]:
    """Agrega un evento a la bitácora del ticket (hace flush, no commit)."""
    ultimo = (
        db.query(TicketAuditoria)
        .filter(TicketAuditoria.ticket_id == ticket.id)
        .order_by(TicketAuditoria.id.desc())
        .first()
    )
    ahora = now_naive()
    actor_id = actor.id if actor is not None else None
    if evento in EVENTOS_DE_LECTURA:
        reciente = (
            db.query(TicketAuditoria.creado_en)
            .filter(
                TicketAuditoria.ticket_id == ticket.id,
                TicketAuditoria.evento == evento,
                TicketAuditoria.actor_usuario_id == actor_id if actor_id else TicketAuditoria.actor_usuario_id.is_(None),
            )
            .order_by(TicketAuditoria.id.desc())
            .first()
        )
        if reciente and ahora - reciente[0] < VENTANA_CONSULTAS:
            return None
    tipo = actor_tipo or ("equipo" if actor is not None else "sistema")
    prev = ultimo.hash if ultimo else ""
    registro = TicketAuditoria(
        ticket_id=ticket.id,
        evento=evento,
        actor_tipo=tipo,
        actor_usuario_id=actor_id,
        detalle=detalle,
        detalle_publico=publico,
        creado_en=ahora,
        hash_prev=prev,
        hash=_firmar(prev, ticket.codigo, evento, f"{tipo}:{actor_id or ''}", detalle, publico, ahora),
    )
    db.add(registro)
    db.flush()
    return registro


def listar(db: Session, ticket: Ticket) -> list[TicketAuditoria]:
    return (
        db.query(TicketAuditoria)
        .filter(TicketAuditoria.ticket_id == ticket.id)
        .order_by(TicketAuditoria.id)
        .all()
    )


def verificar(ticket: Ticket, eventos: list[TicketAuditoria]) -> bool:
    """True si la cadena de hashes del ticket está íntegra."""
    prev = ""
    for e in eventos:
        esperado = _firmar(
            prev, ticket.codigo, e.evento, f"{e.actor_tipo}:{e.actor_usuario_id or ''}",
            e.detalle or "", e.detalle_publico, e.creado_en,
        )
        if e.hash_prev != prev or not hmac.compare_digest(e.hash, esperado):
            return False
        prev = e.hash
    return True


def historial_publico(db: Session, ticket: Ticket) -> list[dict]:
    return [
        {"descripcion": e.detalle_publico, "fecha": e.creado_en}
        for e in listar(db, ticket)
        if e.detalle_publico
    ]
