# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Qué es

Demo de la Cooperativa Telefónica Merlo: asistente conversacional (DeepSeek + tools) con backend FastAPI + PostgreSQL y frontend SolidJS (Vite, JSX). Idioma del producto, comentarios, commits y docs: español (nombres de variables en inglés).

## Comandos

Todo se levanta con Docker (desde CMD, no PowerShell, por la ExecutionPolicy; `scripts\bootstrap-and-smoke.cmd` levanta y corre el smoke):

```bat
copy .env.example .env
docker compose up --build                          :: front :5173, API/docs :8000/docs, Postgres :5432
docker compose --profile smoke run --rm smoke      :: smoke test contra el backend
```

- Smoke test a mano (con el backend ya corriendo): `python backend/scripts/smoke_test.py` (usa `SMOKE_BASE_URL`, default `http://localhost:8000`). No hay suite de tests unitarios ni linter configurados; el smoke test es la única verificación automatizada.
- Frontend sin Docker: `cd frontend && npm run dev | build | preview` (el proxy de Vite apunta a `VITE_PROXY_TARGET`, default `localhost:8000`).
- Producción: `docker-compose.prod.yml` (imágenes de GHCR, solo el frontend publica `127.0.0.1:5173`; nginx sirve el build y proxea al backend). CI en `.github/workflows/ci.yml`: push a `main` → build/push a GHCR → pull + up en el VPS por SSH.
- Datos demo: socios `1001/1002/1003` y `admin`, todos con contraseña `demo1234`; cuentas demo para registro en el README.

## Arquitectura

### Backend (`backend/app`)
- `main.py` registra los routers (`auth, user, agente, reclamos, comercio, guia, viajes, novedades, admin`), monta `/media` (uploads) y en el `lifespan` ejecuta `bootstrap_db()`.
- **Esquema de BD en dos capas**: `backend/scripts/init_db.sql` (solo corre en volúmenes Postgres nuevos) y `bootstrap.py` → `ensure_schema()` con `CREATE/ALTER ... IF NOT EXISTS` idempotentes para volúmenes existentes, más `ensure_seed_passwords()` y datos demo. Al agregar una tabla o columna, hay que reflejarla en ambos lugares.
- Acceso a datos: `database.py` (pool psycopg2, `get_cursor()`), SQL plano en `repositories/*_repo.py`, lógica en `services/`. Auth JWT en `utils/security.py` + `deps.py`; roles `socio`, `user` (registro limitado vinculado a nro. de cuenta) y `admin`.
- `rag/` es un stub (Cohere/Qdrant, `RAG_ENABLED=false`).

### Agente (`backend/app/agente`)
- `agent.py`: `SYSTEM_PROMPT` con el mapeo intención → tool; `_run_deepseek` hace un loop de hasta 4 vueltas de tool-calling con el cliente DeepSeek (`deepseek.py`, API estilo OpenAI) y pasa el rol/token y la **vista actual** del front como contexto.
- Sin `DEEPSEEK_API_KEY`, `intent_fallback.py` clasifica por intenciones y llama a las **mismas tools**: al agregar o cambiar una tool, actualizar el system prompt, el fallback y los chips de `frontend/src/data/chatMenus.js`.
- Tools en `agente/tools/*` se registran en un `ToolRegistry` (`registry.py`; `requires_auth` devuelve `suggest_form` para disparar el login). Cada tool devuelve un dict que `tool_result_to_response` convierte en la respuesta del chat: `{tipo: texto|formulario|datos|accion, contenido, formulario, datos, token, vista, accion}`.

- **Voz**: `routers/agente.py` `POST /agente/voz` recibe WAV crudo (sin `UploadFile`, para que nada toque el disco), valida con `wave`, transcribe con `DeepSeekClient.transcribir` y descarta. Luego el front manda el texto a `/agente/chat` con `canal="voz"` (el prompt pide respuestas cortas). `speechSynthesis` del navegador responde solo si hablaron (el TTS de DeepSeek no tiene español).
- **Memoria y métricas**: `chat_repo` (ventana deslizante por `socio_id` del JWT, solo logueados) y `metricas_repo` (`agente_eventos`, anónimo). Ambas tablas están en `init_db.sql` y en `ensure_schema()`. `Tool(interna=True)` oculta una tool del modelo (`crear_reclamo` solo corre vía `__RECLAMO__` tras confirmar el formulario).
- `senalar_en_pantalla` devuelve `datos.foco` (id de un elemento); el front lo resalta con `utils/foco.js`.

### Frontend (`frontend/src`, SolidJS)
- Layout: contenido 2/3 + chat sticky 1/3 (minimizado = FAB robot). Existe un skill de Cursor en `.cursor/skills/layout-chat-carousel/SKILL.md` que documenta ese patrón (shell, dock del chat, carruseles; CSS en `styles.css`).
- **El chat controla la UI**: la respuesta del agente trae `vista` + `datos`; `store/uiStore.js` (`setVista(vista, payload)`) cambia la vista y `Dashboard/DynamicPanel.jsx` (y `ContentArea.jsx`) renderiza el componente correspondiente (`viajes`, `viaje`, `guia_telefonica`, `streaming`, `cuenta`/`perfil`, `admin`, …). Los botones del index solo cambian de vista sin pasar por el chat; los chips de bienvenida sí escriben al asistente.
- Un servicio/vista nuevo suele tocar: tool + prompt + fallback (backend), `DynamicPanel`/`ContentArea` y `data/siteContent.js` (frontend), y la entrada de proxy en `vite.config.js` / `nginx.conf` si agrega un prefijo de API nuevo.
- Stores en `store/` (`chatStore`, `uiStore`, `userStore`), cliente HTTP en `services/api.js`. Imágenes de marca en `frontend/public/assets/` con nombres exactos (ver README).

### `repomadre/`
Plantilla "repo madre" para adaptar este motor a otros clientes (`AGENTS.md`, `docs/ADAPTAR.md`, `tenant/`). Su regla: no reescribir el motor (tools, auth, SQL, routers base) al adaptar; la identidad del cliente vive en `tenant/` y `public/assets/`.
