import re
from typing import Any

from fastapi import HTTPException, status

from app.repositories import cuenta_repo, socio_repo
from app.utils.security import create_access_token, hash_password, verify_password

USERNAME_RE = re.compile(r"^[A-Za-z0-9._-]{3,40}$")


def _token_payload(socio: dict[str, Any]) -> dict[str, Any]:
    token = create_access_token(
        socio_id=socio["id"],
        nro_socio=socio["nro_socio"],
        rol=socio.get("rol") or "socio",
    )
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": socio_repo.to_public(socio),
    }


def login(nro_socio: str, password: str) -> dict[str, Any]:
    socio = socio_repo.get_by_login(nro_socio)
    if not socio or not verify_password(password, socio["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
        )
    socio_repo.update_ultimo_login(socio["id"])
    return _token_payload(socio)


def register(data: dict[str, Any]) -> dict[str, Any]:
    """Alta de usuario limitado (rol=user) vinculado a un nro. de cuenta."""
    if not data.get("recaptcha_ok"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Confirmá que no sos un robot",
        )

    nro_cuenta = str(data.get("nro_cuenta") or "").strip()
    dni = cuenta_repo.normalize_dni(data.get("dni_titular"))
    email = str(data.get("email") or "").strip().lower()
    username = str(data.get("username") or "").strip()
    password = str(data.get("password") or "")

    if not nro_cuenta:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ingresá el número de cuenta de la factura",
        )
    if len(dni) < 7:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ingresá el DNI del titular",
        )
    if not USERNAME_RE.fullmatch(username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El usuario debe tener 3 a 40 caracteres (letras, números, punto o guión)",
        )
    if "@" not in email or "." not in email.split("@")[-1]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ingresá un correo electrónico válido",
        )
    if len(password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La contraseña debe tener al menos 6 caracteres",
        )

    cuenta = cuenta_repo.get_by_nro(nro_cuenta)
    if not cuenta:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No encontramos ese número de cuenta. Revisalo en la factura del servicio.",
        )
    if cuenta_repo.normalize_dni(cuenta.get("dni_titular")) != dni:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El DNI no coincide con el titular de esa cuenta",
        )

    if socio_repo.get_by_username(username) or socio_repo.get_by_nro_socio(username):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ese nombre de usuario ya está en uso",
        )
    if socio_repo.get_by_email(email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ese correo ya está registrado",
        )

    try:
        socio = socio_repo.create_socio(
            nro_socio=username,
            nombre=cuenta["nombre_titular"],
            email=email,
            password_hash=hash_password(password),
            telefono=None,
            plan=None,
            username=username,
            dni=dni,
            nro_cuenta=cuenta["nro_cuenta"],
            rol="user",
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se pudo registrar (usuario o correo duplicado)",
        ) from exc

    return _token_payload(socio)
