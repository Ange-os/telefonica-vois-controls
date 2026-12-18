"""Smoke test del flujo demo. Ejecutar: python scripts/smoke_test.py"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request

BASE = os.environ.get("SMOKE_BASE_URL", "http://localhost:8000").rstrip("/")


def req(method: str, path: str, body: dict | None = None, token: str | None = None) -> tuple[int, dict]:
    data = None if body is None else json.dumps(body).encode()
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(f"{BASE}{path}", data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=30) as resp:
            raw = resp.read().decode()
            return resp.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode()
        try:
            payload = json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            payload = {"raw": raw}
        return exc.code, payload


def req_raw(path: str, data: bytes, content_type: str = "audio/wav") -> int:
    request = urllib.request.Request(
        f"{BASE}{path}", data=data, headers={"Content-Type": content_type}, method="POST"
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as resp:
            return resp.status
    except urllib.error.HTTPError as exc:
        return exc.code


def wav_silencio(segundos: float) -> bytes:
    import io
    import wave

    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes(b"\x00\x00" * int(16000 * segundos))
    return buf.getvalue()


def wait_health(retries: int = 30, delay: float = 2.0) -> None:
    last: dict | None = None
    for _ in range(retries):
        try:
            code, health = req("GET", "/health")
            if code == 200 and health.get("status") == "ok":
                return
            last = health
        except Exception as exc:  # noqa: BLE001
            last = {"error": str(exc)}
        time.sleep(delay)
    raise AssertionError(f"Backend no respondió /health: {last}")


def main() -> int:
    print(f"Smoke contra {BASE}")
    wait_health()
    print("OK health")

    code, login = req("POST", "/auth/login", {"nro_socio": "1001", "password": "demo1234"})
    assert code == 200 and login.get("access_token"), login
    token = login["access_token"]
    print("OK login 1001")

    code, me = req("GET", "/user/me", token=token)
    assert code == 200 and me.get("nro_socio") == "1001", me
    print("OK /user/me")

    code, saldo = req("GET", "/user/saldo", token=token)
    assert code == 200 and "saldo" in saldo, saldo
    print("OK /user/saldo")

    code, facturas = req("GET", "/user/facturas", token=token)
    assert code == 200 and isinstance(facturas, list) and len(facturas) >= 1, facturas
    print(f"OK /user/facturas ({len(facturas)})")

    code, chat = req("POST", "/agente/chat", {"mensaje": "quiero iniciar sesión"})
    assert code == 200 and chat.get("tipo") in ("formulario", "texto"), chat
    print(f"OK agente login intent -> {chat.get('tipo')}")

    payload = json.dumps({"nro_socio": "1001", "password": "demo1234"})
    code, logged = req("POST", "/agente/chat", {"mensaje": f"__LOGIN__{payload}"})
    assert code == 200 and logged.get("token"), logged
    print("OK agente __LOGIN__")

    code, viajes = req("POST", "/agente/chat", {"mensaje": "quiero ver los viajes", "vista_actual": "home"})
    assert code == 200 and viajes.get("vista") == "viajes", viajes
    assert viajes.get("datos", {}).get("viajes"), viajes
    print("OK agente vista viajes")

    code, guia = req("POST", "/agente/chat", {"mensaje": "abrir guía telefónica"})
    assert code == 200 and guia.get("vista") in ("guia_telefonica", "guia_comercial"), guia
    print("OK agente vista guia_telefonica")

    # --- Voz: el audio se valida y no se guarda ---
    code = req_raw("/agente/voz", b"esto no es un wav")
    assert code in (400, 503), code  # 503 si no hay API key / voz desactivada
    print(f"OK /agente/voz rechaza audio inválido ({code})")
    code = req_raw("/agente/voz", wav_silencio(60))
    assert code in (413, 503), code
    print(f"OK /agente/voz rechaza audio demasiado largo ({code})")

    # --- Reclamo dictado: abre el formulario prellenado, NO crea el reclamo ---
    code, rec = req(
        "POST",
        "/agente/chat",
        {"mensaje": "no tengo internet en Belgrano 210", "canal": "voz", "duracion_audio_ms": 3000},
    )
    assert code == 200 and rec.get("tipo") == "formulario", rec
    assert rec["formulario"]["nombre"] == "reclamo" and "valores" in rec["formulario"], rec
    print("OK reclamo dictado -> formulario prellenado")

    # --- El agente señala la pantalla ---
    code, pk = req("POST", "/agente/chat", {"mensaje": "cuánto sale el internet"})
    assert code == 200 and pk.get("datos", {}).get("foco") == "packs-internet", pk
    print("OK agente señala packs-internet")

    # --- Memoria: ventana deslizante por socio (necesita DeepSeek para guardar turnos) ---
    code, _ = req("DELETE", "/agente/memoria", token=token)
    assert code == 200, code
    code, _ = req("DELETE", "/agente/memoria")
    assert code == 401, code
    print("OK /agente/memoria")

    # --- Métricas: solo admin ---
    code, _ = req("GET", "/admin/metricas", token=token)
    assert code == 403, code
    code, adm = req("POST", "/auth/login", {"nro_socio": "admin", "password": "demo1234"})
    assert code == 200, adm
    code, met = req("GET", "/admin/metricas?dias=30", token=adm["access_token"])
    assert code == 200 and met.get("total", 0) >= 1 and "temas" in met, met
    print(f"OK /admin/metricas (total={met['total']})")

    print("SMOKE OK")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # noqa: BLE001
        print(f"SMOKE FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
