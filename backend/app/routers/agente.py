import io
import logging
import time
import wave
from collections import defaultdict, deque
from typing import Annotated

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.agente.agent import _client, procesar_mensaje
from app.config import settings
from app.deps import get_current_socio_id
from app.models.schemas import ChatRequest, ChatResponse, VozResponse
from app.repositories import chat_repo, metricas_repo

router = APIRouter(prefix="/agente", tags=["agente"])
log = logging.getLogger("agente.voz")

# Límite por IP en memoria (la IP es falsificable por cabecera: la garantía real es el tope diario)
_pedidos: dict[str, deque[float]] = defaultdict(deque)


def _limitar_ip(ip: str) -> None:
    ahora = time.monotonic()
    cola = _pedidos[ip]
    while cola and ahora - cola[0] > 60:
        cola.popleft()
    if len(cola) >= settings.voz_max_pedidos_minuto:
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "Demasiados audios seguidos. Esperá un momento.")
    cola.append(ahora)
    if len(_pedidos) > 5000:  # evita crecer sin límite
        for k in [k for k, v in _pedidos.items() if not v or ahora - v[-1] > 60]:
            _pedidos.pop(k, None)


@router.post("/chat", response_model=ChatResponse)
async def chat(body: ChatRequest) -> dict:
    return await procesar_mensaje(
        mensaje=body.mensaje,
        token=body.token,
        vista_actual=body.vista_actual,
        canal=body.canal,
        duracion_audio_ms=body.duracion_audio_ms,
    )


@router.post("/voz", response_model=VozResponse)
async def voz(request: Request) -> dict:
    """Recibe WAV crudo (audio/wav), lo transcribe y lo descarta: el audio nunca toca el disco."""
    if not settings.voz_enabled or not _client.enabled:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "La voz no está disponible. Escribime tu consulta.")
    _limitar_ip(request.client.host if request.client else "?")
    if metricas_repo.segundos_audio_hoy() >= settings.voz_max_segundos_dia:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Por hoy la voz llegó a su límite. Escribime tu consulta.")

    tope = settings.voz_max_segundos * 96000 + 4096  # 48 kHz, 16 bits, mono
    chunks: list[bytes] = []
    total = 0
    async for chunk in request.stream():
        total += len(chunk)
        if total > tope:
            raise HTTPException(status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, "El audio es demasiado largo.")
        chunks.append(chunk)
    audio = b"".join(chunks)

    try:
        with wave.open(io.BytesIO(audio), "rb") as w:
            duracion = w.getnframes() / float(w.getframerate())
            valido = w.getnchannels() in (1, 2) and w.getsampwidth() == 2
    except (wave.Error, EOFError, ZeroDivisionError):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Audio inválido: se espera WAV de 16 bits.") from None
    if not valido:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Audio inválido: se espera WAV de 16 bits.")
    if duracion > settings.voz_max_segundos:
        raise HTTPException(status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, "El audio es demasiado largo.")

    try:
        texto = await _client.transcribir(audio)
    except httpx.TimeoutException:
        raise HTTPException(status.HTTP_504_GATEWAY_TIMEOUT, "El reconocimiento de voz tardó demasiado.") from None
    except Exception as exc:  # noqa: BLE001
        log.warning("ASR falló (%s)", type(exc).__name__)
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, "No pude procesar el audio. Probá de nuevo o escribime.") from None
    finally:
        del audio, chunks

    if not texto:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "No te escuché bien. ¿Podés repetirlo?")
    return {"texto": texto, "duracion_ms": int(duracion * 1000)}


@router.delete("/memoria")
def borrar_memoria(socio_id: Annotated[int, Depends(get_current_socio_id)]) -> dict:
    chat_repo.borrar(socio_id)
    return {"ok": True}
