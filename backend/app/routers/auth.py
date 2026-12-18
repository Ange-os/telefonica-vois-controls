from fastapi import APIRouter

from app.models.schemas import LoginRequest, LoginResponse, RegisterRequest, SocioPublic
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
def login(body: LoginRequest) -> dict:
    return auth_service.login(body.nro_socio, body.password)


@router.post("/register", response_model=LoginResponse)
def register(body: RegisterRequest) -> dict:
    return auth_service.register(body.model_dump())
