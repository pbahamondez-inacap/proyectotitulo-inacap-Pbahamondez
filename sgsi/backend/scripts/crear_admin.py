"""Crea la cuenta inicial de administrador de sistema del SGSI.

Uso (desde la carpeta backend, con el entorno virtual activo):

    python scripts/crear_admin.py --username admin.sistema

La contraseña se solicita de forma interactiva. También puede entregarse con la
variable de entorno SGSI_ADMIN_PASSWORD, pensada para automatizaciones controladas.

El script no carga datos de demostración: solo crea el esquema si no existe y la
cuenta administradora. Para reiniciar la contraseña de una cuenta existente use
--reset.
"""
from __future__ import annotations

import argparse
import getpass
import os
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.database import Base, SessionLocal, engine  # noqa: E402
from app.models import Role, Usuario  # noqa: E402
from app.security import hash_password  # noqa: E402


def _password_from_args(args: argparse.Namespace) -> str:
    password = args.password or os.getenv("SGSI_ADMIN_PASSWORD")
    if password:
        return password
    first = getpass.getpass("Contraseña del administrador: ")
    second = getpass.getpass("Repita la contraseña: ")
    if first != second:
        raise SystemExit("Las contraseñas no coinciden.")
    return first


def main() -> int:
    parser = argparse.ArgumentParser(description="Crea la cuenta inicial de administrador del SGSI.")
    parser.add_argument("--username", default=os.getenv("SGSI_ADMIN_USERNAME", "admin.sistema"))
    parser.add_argument("--name", default=os.getenv("SGSI_ADMIN_NAME", "Administrador de Sistema"))
    parser.add_argument("--password", default=None, help="Opcional; si se omite se solicita de forma interactiva.")
    parser.add_argument("--reset", action="store_true", help="Actualiza la contraseña si la cuenta ya existe.")
    args = parser.parse_args()

    password = _password_from_args(args)
    if len(password) < 12:
        print("Error: la contraseña debe tener al menos 12 caracteres.", file=sys.stderr)
        return 2

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        user = db.query(Usuario).filter(Usuario.username == args.username).first()
        if user and not args.reset:
            print(
                f"Error: el usuario '{args.username}' ya existe. Use --reset para cambiar su contraseña.",
                file=sys.stderr,
            )
            return 3
        if user:
            user.nombre_completo = args.name
            user.rol = Role.admin_sistema
            user.activo = True
            user.password_hash = hash_password(password)
            accion = "actualizada"
        else:
            db.add(
                Usuario(
                    username=args.username,
                    nombre_completo=args.name,
                    rol=Role.admin_sistema,
                    activo=True,
                    password_hash=hash_password(password),
                )
            )
            accion = "creada"
        db.commit()
        print(f"Cuenta de administrador {accion}: {args.username} (rol admin_sistema).")
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())
