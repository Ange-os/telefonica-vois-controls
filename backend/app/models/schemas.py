from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, EmailStr, Field

VistaUI = Literal[
    "home",
    "cuenta",
    "perfil",
    "admin",
    "viajes",
    "viaje",
    "guia_comercial",
    "guia_telefonica",
    "streaming",
    "faq",
    "telefonia",
    "internet",
    "television",
    "gnc",
    "gas",
    "sepelio",
    "novedad",
]


class LoginRequest(BaseModel):
    nro_socio: str
    password: str


class RegisterRequest(BaseModel):
    nro_cuenta: str = Field(min_length=1, max_length=20)
    dni_titular: str = Field(min_length=7, max_length=20)
    email: EmailStr
    username: str = Field(min_length=3, max_length=40)
    password: str = Field(min_length=6)
    recaptcha_ok: bool = False


class SocioPublic(BaseModel):
    id: int
    nro_socio: str
    username: str | None = None
    nombre: str
    email: str
    telefono: str | None = None
    plan: str | None = None
    saldo: Decimal
    rol: str = "socio"
    dni: str | None = None
    nro_cuenta: str | None = None
    ultimo_login: datetime | None = None


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: SocioPublic


class SaldoResponse(BaseModel):
    saldo: Decimal
    proximos_vencimientos: list[dict[str, Any]]


class FacturaOut(BaseModel):
    id: int
    periodo: str | None
    monto: Decimal
    vencimiento: date | None
    estado: str


class ChatRequest(BaseModel):
    mensaje: str
    token: str | None = None
    vista_actual: VistaUI | str | None = None
    canal: Literal["texto", "voz"] = "texto"
    duracion_audio_ms: int = Field(default=0, ge=0, le=120000)


class VozResponse(BaseModel):
    texto: str
    duracion_ms: int


class ChatResponse(BaseModel):
    tipo: Literal["texto", "formulario", "datos", "accion"]
    contenido: str
    formulario: dict[str, Any] | None = None
    datos: dict[str, Any] | None = None
    token: str | None = None
    vista: VistaUI | str | None = None
    accion: dict[str, Any] | None = None


class ReclamoCreate(BaseModel):
    nombre: str
    apellido: str
    reclamo: str
    direccion: str
    referencia: str | None = None
    latitud: float | None = None
    longitud: float | None = None
    telefono_contacto: str | None = None


class ComercioCreate(BaseModel):
    nombre: str
    rubro: str
    direccion: str
    telefono: str | None = None
    beneficio: str | None = None


class NovedadCreate(BaseModel):
    titulo: str
    texto: str
    fecha: str | None = None
    imagen: str | None = None


class NovedadUpdate(BaseModel):
    titulo: str
    texto: str
    fecha: str | None = None
    imagen: str | None = None


class GuiaContactoCreate(BaseModel):
    nombre: str
    telefono: str | None = None
    direccion: str


class ViajeCreate(BaseModel):
    slug: str = Field(min_length=2, max_length=80)
    titulo: str
    subtitulo: str | None = None
    fecha_texto: str | None = None
    aereos_texto: str | None = None
    incluye: list[str] = Field(default_factory=list)
    imagen_portada: str | None = None
    imagenes: list[str] = Field(default_factory=list)
    orden: int = 0
