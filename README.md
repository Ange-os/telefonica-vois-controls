# Cooperativa Telefónica Merlo — Demo

Asistente conversacional (DeepSeek + tools) con FastAPI, PostgreSQL y SolidJS.

## Levantar con Docker

Preferí **CMD** (no PowerShell) si tenés problemas de ExecutionPolicy:

```bat
cd /d d:\Proyecode\TELEFONICA
copy .env.example .env
docker compose up --build
```

Atajo: doble clic en `scripts\bootstrap-and-smoke.cmd` (levanta + smoke).

- Frontend: http://localhost:5173
- API / docs: http://localhost:8000/docs

Sin `DEEPSEEK_API_KEY`, el agente usa un clasificador por intenciones que llama a las **mismas tools**.

Smoke manual:

```bat
docker compose --profile smoke run --rm smoke
```

## Despliegue VPS (`https://telefonica.xia.ar`)

CloudPanel hace reverse proxy + SSL hacia `127.0.0.1:5173`. En el VPS no uses el compose de desarrollo.

```bash
git clone git@github.com:Ange-os/telefonica-vois-controls.git
cd telefonica-vois-controls
cp .env.example .env
# Editar .env: POSTGRES_PASSWORD, JWT_SECRET, DEEPSEEK_API_KEY
# CORS_ORIGINS=https://telefonica.xia.ar
sh deploy/vps-first-boot.sh
```

Compose de producción: `docker-compose.prod.yml`

- Frontend publicado solo en `127.0.0.1:5173` (CloudPanel)
- Backend y Postgres sin puertos en el host
- Nginx sirve el build estático y proxea `/auth`, `/agente`, etc. al backend

Probar desde el VPS: `curl -sS http://127.0.0.1:5173/health`  
Probar público: `https://telefonica.xia.ar/health`

## CI/CD (GitHub Actions → GHCR → VPS)

Al pushear a `main` se construyen las imágenes (con cache) y se publican en GHCR. El VPS solo hace `pull` + `up` (no compila).

En el repo de GitHub → Settings → Secrets and variables → Actions, creá:

| Secret | Valor |
|--------|--------|
| `VPS_HOST` | IP o hostname del VPS |
| `VPS_USER` | usuario SSH (ej. `root`) |
| `VPS_SSH_KEY` | clave privada SSH (completa, con `BEGIN`/`END`) |
| `DEPLOY_PATH` | ruta del clone, ej. `/opt/telefonica` |

El VPS necesita Docker, el repo clonado en `DEPLOY_PATH` (con deploy key si el repo es privado) y el `.env` de producción. Después de la primera vez, cada push a `main` actualiza el sitio.

Si las imágenes de GHCR son privadas, el workflow ya hace `docker login` en el VPS con `GITHUB_TOKEN`. Para un pull manual: Settings → Packages → visibilidad pública, o un PAT con `read:packages`.

## Socios de prueba

| Nro socio / usuario | Contraseña | Nombre |
|---------------------|------------|--------|
| 1001 | demo1234 | María Gómez |
| 1002 | demo1234 | Juan Pérez |
| 1003 | demo1234 | Ana Rodríguez |
| admin | demo1234 | Admin |

## Registro de usuario (rol limitado)

Los usuarios nuevos (`rol=user`) se vinculan al **número de cuenta** de la factura. En el chat, chip **Registrarme**.

Cuentas demo (DNI del titular):

| Nro. de cuenta | DNI titular | Titular |
|----------------|-------------|---------|
| 1001 | 27111222 | María Gómez |
| 1002 | 30122333 | Juan Pérez |
| 1003 | 32133444 | Ana Rodríguez |

Después ingresan con el **nombre de usuario** que eligieron (no hace falta el nro. de socio). El usuario limitado ve facturas y reclamos de esa cuenta; no puede anotar comercios.

## Flujo demo

1. Index a la izquierda; chat sticky abierto a la derecha (minimizar = FAB robot).
2. Tocá un servicio o un chip del mensaje de bienvenida.
3. Packs de megas → WhatsApp. Turismo → grilla de viajes. Merlo TV → streaming.
4. Login (1001 / demo1234) → Mi perfil con deudas; nav Inicio ↔ Mi perfil.

## UX dinámica

Layout desktop: **2/3 contenido** (index o servicio) + **1/3 chat sticky** (abierto al entrar; minimizar → FAB robot con badge).

Index: hero/carrusel con imágenes → servicios → packs (WhatsApp) → misión/visión/valores → novedades → ubicación.

### Imágenes de marca

Copiá los archivos en `frontend/public/assets/` (nombres exactos):

| Archivo | Uso |
|---------|-----|
| `logo.png` | Header |
| `bot.png` | FAB abrir/cerrar chat |
| `carousel/slide-1.png` | Hero slide 1 |
| `carousel/slide-2.png` | Hero slide 2 |
| `carousel/slide-3.png` | Hero slide 3 |
| `servicios/default.png` | Fondo al hover de la sección servicios |
| `servicios/*.png` | Fondo hover y página de cada servicio |
| `novedades/n1.jpg` … `n5.jpg` | Fotos del carrusel de novedades |

Detalle: `frontend/public/assets/README.md`.

## Nuevas funciones demo

- **UX:** botones del index solo cambian vista (sin chat). Chips de bienvenida sí escriben al asistente.
- **Admin:** login `admin` / `demo1234` → panel reclamos, comercios pendientes, novedades.
- **Perfil:** boleta HTML/PDF + “Pedir pago en chat” → botón Mercado Pago demo.
- **Reclamos:** form en chat + geolocalización opcional.
- **Guía:** búsqueda SQL; alta de comercio (socio) queda pendiente.
- **RAG:** stub en `backend/app/rag/` (Cohere/Qdrant después).

## Voz, memoria y métricas

- **Hablar con el asistente:** botón de micrófono en el chat (tocar para hablar; corta solo al detectar silencio, máx. 45 s). El navegador graba y convierte a WAV 16 kHz; `POST /agente/voz` lo transcribe con la API de voz de DeepSeek y lo descarta. **El audio nunca se guarda** (ni disco, ni base, ni `/data/uploads`): vive solo en memoria durante la transcripción.
- **Respuesta en voz:** solo si el usuario habló. Usa `speechSynthesis` del navegador (voz es-AR si existe) y se puede silenciar. El micrófono exige HTTPS o `localhost`.
- **Límites de gasto:** `VOZ_MAX_SEGUNDOS`, `VOZ_MAX_SEGUNDOS_DIA` y 10 audios/min por IP.
- **Memoria del chat:** solo usuarios logueados; ventana de `CHAT_MEMORIA_MAX` mensajes (sale siempre el más viejo) y `CHAT_MEMORIA_DIAS` días. Botón 🗑 y `DELETE /agente/memoria` la borran; no se guardan mensajes que mencionen contraseñas.
- **Métricas admin:** tabla `agente_eventos` con contadores anónimos (canal, rol, tema, origen). Sin texto, socio ni IP; se purga a 180 días. Panel: Admin → «Uso del asistente».
- **Modelo:** `DEEPSEEK_MODEL=deepseek-flash` (`deepseek-chat` fue dado de baja). Cambiarlo también en el `.env` del VPS.
