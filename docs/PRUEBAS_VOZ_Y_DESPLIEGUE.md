# Probar la voz en el celular y desplegar al servidor

El micrófono del navegador **solo funciona en un contexto seguro**: HTTPS o `localhost`.
Si abrís `http://192.168.x.x:5173` desde el celular, el botón de voz no puede grabar.
Por eso, para probar en el teléfono hay que darle una dirección HTTPS (túnel) o hacer que el celular vea la PC como `localhost`.

---

## Parte 1 — Probar en local

### 1. Levantar el proyecto

```bat
cd /d d:\Proyecode\TELEFONICA
copy .env.example .env          :: solo la primera vez
docker compose up --build
```

En `.env` necesitás una `DEEPSEEK_API_KEY` real: sin ella la voz responde 503 («La voz no está disponible») y el asistente usa solo el clasificador local.
Comprobá `DEEPSEEK_MODEL=deepseek-flash`.

- Frontend: http://localhost:5173
- API / docs: http://localhost:8000/docs

En la **PC**, `http://localhost:5173` ya es un contexto seguro: sirve para una primera prueba del micrófono con Chrome o Edge.

### 2. Probar desde el celular — elegí una opción

| Opción | Sirve para | Necesita |
|---|---|---|
| **A. Túnel Cloudflare** (recomendada) | iPhone y Android, cualquier red | instalar `cloudflared`, sin cuenta |
| **B. Android por USB** | solo Android | cable USB, `adb` |
| **C. Flag de Chrome en Android** | solo Android, misma Wi-Fi | tocar un flag |

#### Opción A — Túnel HTTPS con cloudflared (iPhone y Android)

1. Instalar una vez: `winget install Cloudflare.cloudflared` (abrir una terminal nueva después).
2. Con el proyecto levantado, en otra terminal:

   ```bat
   cloudflared tunnel --url http://localhost:5173
   ```

3. Aparece una dirección como `https://algo-aleatorio.trycloudflare.com`. Abrila en el celular.
4. El túnel apunta al frontend (5173); Vite ya reenvía `/agente`, `/auth`, etc. al backend, así que **no hace falta exponer el puerto 8000**.
5. Cortá el túnel con `Ctrl+C` al terminar.

> **Ojo:** cualquiera que tenga esa dirección puede entrar a tu demo mientras el túnel esté abierto (el admin demo usa `demo1234`) y gastar tu cuota de DeepSeek. No la compartas y cerralo al terminar. Los límites de voz (`VOZ_MAX_SEGUNDOS_DIA`, 10 audios por minuto) acotan el gasto.

Alternativa: **ngrok** (`ngrok http 5173`, requiere cuenta y authtoken). Los dominios `*.trycloudflare.com`, `*.ngrok-free.app`, `*.ngrok.app`, `*.ngrok.io` y `*.loca.lt` ya están permitidos en `frontend/vite.config.js`. Para otro dominio: `VITE_ALLOWED_HOSTS=mi.dominio.com` en el servicio `frontend` de `docker-compose.yml`.

Si ves «Blocked request. This host is not allowed», el dominio del túnel no está en esa lista.

#### Opción B — Android por USB (sin túnel)

El celular ve el puerto de la PC como su propio `localhost`, que cuenta como seguro.

1. En el celular: Opciones de desarrollador → activar **Depuración USB**; conectar el cable y aceptar.
2. En la PC: `adb reverse tcp:5173 tcp:5173`
3. En Chrome del celular abrir `http://localhost:5173`.

#### Opción C — Flag de Chrome en Android (misma Wi-Fi)

1. Averiguá la IP de la PC (`ipconfig`), por ejemplo `192.168.1.20`. Permití el puerto 5173 en el firewall de Windows si no abre.
2. En Chrome del celular: `chrome://flags/#unsafely-treat-insecure-origin-as-secure`
3. Activar el flag, escribir `http://192.168.1.20:5173`, reiniciar Chrome y abrir esa dirección.

No funciona en iPhone: ahí usá la opción A.

### 3. Qué probar (lista de verificación)

**Voz**
- [ ] Primer toque en el micrófono: el navegador pide permiso y aparece el aviso «el audio no se guarda».
- [ ] Decir «¿cuánto sale el internet?»: se transcribe, la página va a los planes y los resalta, y el asistente **responde en voz alta**.
- [ ] Escribir una pregunta: responde **solo por texto**.
- [ ] Botón 🔇: silencia las respuestas; tocar el micrófono mientras habla lo interrumpe.
- [ ] Decir «no tengo internet en Belgrano 210»: abre el formulario de reclamo con los datos en verde; **no** se crea el reclamo hasta tocar Enviar.
- [ ] Permiso de micrófono denegado: mensaje claro, sin romper el chat.
- [ ] Quedarse callado: la grabación corta sola a los 8 s sin voz.
- [ ] Decir una contraseña: el asistente no la pide ni la repite; el login se hace en el formulario.

**Memoria y métricas**
- [ ] Iniciar sesión (`1001` / `demo1234`), pedir las deudas y luego «¿y la otra factura?»: entiende la referencia.
- [ ] Botón 🗑 borra lo que recuerda; cerrar sesión deja el chat solo con la bienvenida.
- [ ] Entrar como `admin` / `demo1234` → «Uso del asistente»: aparecen consultas, % por voz y temas.

**Sin guardar audios** (verificación importante para la oferta)
- [ ] Tras varias consultas: `docker compose exec backend ls /data/uploads` solo muestra `novedades`, y `docker compose exec backend find /tmp -type f` no muestra audios.

**Smoke automático**

```bat
docker compose --profile smoke run --rm smoke
```

### Problemas frecuentes

| Síntoma | Causa / solución |
|---|---|
| No aparece el botón de micrófono | Estás en HTTP sin `localhost`, o el navegador no soporta `MediaRecorder` (Safari viejo). Usá HTTPS. |
| «La voz no está disponible» | Falta `DEEPSEEK_API_KEY`, `VOZ_ENABLED=false`, o se llegó al tope diario. |
| «No te escuché bien» | Audio sin voz o muy bajo; acercarse al micrófono. |
| Responde pero no habla | El celular está en silencio, o no tiene voces en español instaladas (se usa la que haya). En iPhone, la primera vez debe iniciarse con un toque. |
| `Blocked request. This host is not allowed` | Dominio del túnel no permitido: ver `VITE_ALLOWED_HOSTS`. |
| El chat funciona pero responde «de memoria» | DeepSeek falló y se usó el clasificador local; mirar `docker compose logs backend` (aparece «DeepSeek falló (…)»). |

---

## Parte 1b — Subdominio de pruebas en un VPS con CloudPanel (`telefonica.agrs.site`)

> Si el VPS de pruebas es nuevo y sin CloudPanel, saltá a la Parte 1c.

Alternativa estable al túnel: un entorno de pruebas con HTTPS propio, **aislado de producción**, en el mismo VPS.
El dominio de pruebas es `agrs.site`; acá se usa `telefonica.agrs.site` (podés elegir otro subdominio).

Qué comparte con producción: nada. Usa otro proyecto de Compose (`telefonica-test`), otra base y otros volúmenes, otra red, otro puerto (`127.0.0.1:5174`) y su propio `.env.test` con secretos distintos.
Se construye desde el código del repo (no usa las imágenes de GHCR), así que podés probar una rama antes de publicar.

### Pasos

1. **DNS:** en el panel donde está `agrs.site`, crear un registro `A` de `telefonica` hacia la IP del VPS. Si el DNS está en Cloudflare, dejarlo en «Solo DNS» (nube gris) hasta emitir el certificado.
2. **CloudPanel → Sites → Add Site → Create a Reverse Proxy:**
   - Domain Name: `telefonica.agrs.site`
   - Reverse Proxy Url: `http://127.0.0.1:5174`
3. **SSL:** en el sitio → SSL/TLS → New Let's Encrypt Certificate.
4. **Vhost** del sitio (dentro del `server { … }`):
   ```
   client_max_body_size 10m;            # audios de hasta ~1,4 MB (si no, 413)
   add_header X-Robots-Tag "noindex, nofollow" always;
   ```
5. **Barrera de acceso** (imprescindible: las cuentas demo usan `demo1234` y cada consulta de voz gasta saldo): CloudPanel → el sitio → Security → **Basic Auth**, o restringir por IP.
6. **Código y secretos en el VPS:**
   ```bash
   git clone <url-del-repo-nuevo> telefonica-test   # carpeta aparte del checkout de producción
   cd telefonica-test
   git checkout <rama-a-probar>   # o dejar main
   cp .env.test.example .env.test       # editar: POSTGRES_PASSWORD, JWT_SECRET, DEEPSEEK_API_KEY
   ```
   `.env.test` está en `.gitignore`: no se sube.
7. **Levantar** (siempre con `--env-file .env.test`; sin él Compose lee el `.env` de producción):
   ```bash
   docker compose --env-file .env.test -f docker-compose.test.yml up -d --build
   docker compose --env-file .env.test -f docker-compose.test.yml ps
   curl -sS http://127.0.0.1:5174/health
   ```
8. Abrir `https://telefonica.agrs.site` en el celular (entra con la clave del Basic Auth) y recorrer la lista de verificación de la Parte 1.

### Mantenimiento

```bash
# actualizar con cambios nuevos
git pull && docker compose --env-file .env.test -f docker-compose.test.yml up -d --build
# ver logs
docker compose --env-file .env.test -f docker-compose.test.yml logs -f backend
# apagar al terminar (conserva datos) / apagar y borrar datos
docker compose --env-file .env.test -f docker-compose.test.yml down
docker compose --env-file .env.test -f docker-compose.test.yml down -v
```

Al terminar el ciclo de pruebas: `down`, y borrar el registro DNS y el sitio en CloudPanel si ya no se usa.
El build en el VPS consume CPU y memoria unos minutos; hacerlo fuera de horas de uso.

---

## Parte 1c — VPS nuevo, desde cero (sin CloudPanel)

Para un VPS limpio dedicado a pruebas (Ubuntu/Debian). No toca producción porque es otra máquina, y el CI de este repo (`.github/workflows/ci.yml`) solo despliega al VPS de producción si están cargados los secretos `VPS_HOST`, `VPS_USER`, `VPS_SSH_KEY` y `DEPLOY_PATH`; en un repo nuevo no existen, así que el job de despliegue falla sin tocar nada.

### 0. En tu PC: subir el repositorio

El repositorio es nuevo y tiene un único commit en `main`. Crear un repositorio vacío en GitHub (sin README) y subirlo:

```bat
git remote add origin <url-del-repo-nuevo>
git push -u origin main
```

Si el repo es privado, el VPS necesita una *deploy key* de solo lectura:

```bash
# en el VPS
ssh-keygen -t ed25519 -f ~/.ssh/telefonica_deploy -N ""
cat ~/.ssh/telefonica_deploy.pub           # copiar
# GitHub → repo → Settings → Deploy keys → Add deploy key (sin permiso de escritura)
printf 'Host github.com\n  IdentityFile ~/.ssh/telefonica_deploy\n  IdentitiesOnly yes\n' >> ~/.ssh/config
```

### 1. DNS

Registro `A` de `telefonica` (en `agrs.site`) hacia la IP del VPS nuevo. Si el DNS está en Cloudflare, dejalo en «Solo DNS» (nube gris) hasta que se emita el certificado. Tiene que resolver **antes** de levantar Caddy.

### 2. Preparar el VPS (una sola vez)

```bash
# como root o con sudo
apt update && apt install -y git ufw curl
curl -fsSL https://get.docker.com | sh         # instala Docker + Compose
ufw allow 22 && ufw allow 80 && ufw allow 443 && ufw --force enable
```

Solo se abren 22, 80 y 443: Postgres y el backend no se publican.

### 3. Código y secretos

```bash
git clone <url-del-repo-nuevo> telefonica-test && cd telefonica-test

cp .env.test.example .env.test                 # editar: POSTGRES_PASSWORD, JWT_SECRET, DEEPSEEK_API_KEY, SITE_DOMAIN
cp deploy/Caddyfile.test.example deploy/Caddyfile.test
docker run --rm caddy:2-alpine caddy hash-password --plaintext 'UNA-CLAVE-DE-ACCESO'
# pegar el hash que imprime en lugar de HASH_AQUI dentro de deploy/Caddyfile.test
```

Usuario de acceso: `pruebas` (cambiable en el Caddyfile). Es la barrera que evita que el sitio sea público con las cuentas demo.

### 4. Levantar

```bash
docker compose --env-file .env.test -f docker-compose.test.yml --profile https up -d --build
docker compose --env-file .env.test -f docker-compose.test.yml --profile https ps
docker compose --env-file .env.test -f docker-compose.test.yml logs --tail=30 caddy    # certificado emitido
curl -sS -u pruebas:UNA-CLAVE-DE-ACCESO https://telefonica.agrs.site/health
```

La primera construcción tarda unos minutos. Después, abrir `https://telefonica.agrs.site` en el celular, ingresar la clave de acceso y recorrer la lista de verificación de la Parte 1.

### 5. Actualizar y apagar

```bash
git pull && docker compose --env-file .env.test -f docker-compose.test.yml --profile https up -d --build
docker compose --env-file .env.test -f docker-compose.test.yml --profile https down        # apagar (conserva datos)
```

Cuando esté probado, el flujo de la Parte 2 lo lleva a producción.
Si el VPS de pruebas queda solo para esto, se puede dejar encendido; ocupa poco si no hay tráfico.

---

## Parte 2 — Despliegue al servidor (`https://telefonica.xia.ar`)

El servidor ya tiene HTTPS (CloudPanel), así que **la voz funciona sin cambios en el cliente**.

### 1. Antes de desplegar

1. **Probar todo lo de la Parte 1 con la API key real.** Si DeepSeek devuelve algo distinto de lo documentado (transcripción, parámetro `thinking`), corregirlo antes de publicar.
2. **Editar el `.env` del VPS** (no está en git):
   ```
   DEEPSEEK_API_KEY=...
   DEEPSEEK_MODEL=deepseek-flash      # deepseek-chat fue dado de baja
   CORS_ORIGINS=https://telefonica.xia.ar
   VOZ_ENABLED=true
   VOZ_MAX_SEGUNDOS=45
   VOZ_MAX_SEGUNDOS_DIA=7200          # tope de gasto diario (2 h de audio)
   CHAT_MEMORIA_MAX=20
   CHAT_MEMORIA_DIAS=30
   ```
   Con `JWT_SECRET` y `POSTGRES_PASSWORD` propios (no los de demo).
3. **CloudPanel: subir el límite de tamaño del cuerpo.** El nginx de CloudPanel está delante del nginx del contenedor y por defecto puede rechazar cuerpos grandes: un audio de 45 s pesa ~1,4 MB y daría **413**. En CloudPanel → el sitio → *Vhost*, dentro del `server { … }`:
   ```
   client_max_body_size 10m;
   ```
   (el nginx del contenedor ya acepta 6 MB en `/agente/voz` y 10 MB en el resto).
4. **Base de datos: no hace falta migrar a mano.** Al arrancar, el backend crea `chat_mensajes` y `agente_eventos` (`ensure_schema()`), también en el volumen Postgres existente. No borres el volumen `pgdata`.

### 1b. VPS nuevo + secretos de GitHub (una sola vez)

Repo: `https://github.com/Ange-os/telefonica-vois-controls`. Como es un repo y un VPS nuevos, hay que cargar a mano lo que el otro tenía.

**En el VPS** (Ubuntu/Debian, como root o usuario con sudo):

```bash
curl -fsSL https://get.docker.com | sh                     # Docker + compose
mkdir -p /opt/telefonica && cd /opt/telefonica
git clone https://github.com/Ange-os/telefonica-vois-controls.git .   # repo privado: usar un deploy key o token
cp .env.example .env && nano .env                          # valores de la sección 1, punto 2
# Clave SSH solo para el CI (sin passphrase):
ssh-keygen -t ed25519 -f ~/.ssh/ci_deploy -N "" -C "ci-telefonica"
cat ~/.ssh/ci_deploy.pub >> ~/.ssh/authorized_keys
cat ~/.ssh/ci_deploy                                       # esto va en VPS_SSH_KEY
```

Si el repo es privado, `git pull` en el VPS necesita credenciales: agregá una *deploy key* de solo lectura (GitHub → Settings → Deploy keys) o clonalo por HTTPS con un token.

**En GitHub** → repo → *Settings → Secrets and variables → Actions → New repository secret*:

| Secreto | Valor |
|---|---|
| `VPS_HOST` | IP o dominio del VPS |
| `VPS_USER` | usuario SSH (ej. `root`) |
| `VPS_SSH_KEY` | contenido completo de la clave privada `ci_deploy` (con las líneas `BEGIN/END`) |
| `DEPLOY_PATH` | `/opt/telefonica` |

Con la CLI de GitHub (`gh auth login` primero): `gh secret set VPS_HOST -R Ange-os/telefonica-vois-controls`, y lo mismo con los otros tres (`gh secret set VPS_SSH_KEY < ~/.ssh/ci_deploy`).

Las claves de la app (`DEEPSEEK_API_KEY`, `JWT_SECRET`, `POSTGRES_PASSWORD`, etc.) **no van a GitHub**: viven en el `.env` del VPS, que el CI nunca toca.

Además, en *Settings → Actions → General → Workflow permissions* dejá "Read and write permissions" (el CI publica las imágenes en GHCR con `GITHUB_TOKEN`). Si las imágenes en GHCR quedan privadas, el login del job ya las baja con ese mismo token.

### 2. Desplegar

**Automático (CI/CD):** un push a `main` construye las imágenes, las publica en GHCR y el VPS hace `pull` + `up`.

```bat
git status                       :: revisá qué archivos entran en el commit
git add <archivos>
git commit -m "voz, memoria, métricas y señalado en pantalla"
git push origin main
```

Seguir el workflow en GitHub → Actions (`CI/CD`). El job `deploy` requiere los secretos `VPS_HOST`, `VPS_USER`, `VPS_SSH_KEY` y `DEPLOY_PATH` (ver README).

**Manual** (primera vez o si el CI falla), por SSH en el VPS:

```bash
cd /opt/telefonica            # DEPLOY_PATH
git pull --ff-only origin main
docker compose -f docker-compose.prod.yml pull
docker compose -f docker-compose.prod.yml up -d --remove-orphans
docker compose -f docker-compose.prod.yml ps
```

### 3. Verificar en producción

```bash
curl -sS http://127.0.0.1:5173/health                # en el VPS
curl -sS https://telefonica.xia.ar/health            # público
docker compose -f docker-compose.prod.yml logs --tail=50 backend
```

Luego, desde el celular, abrir `https://telefonica.xia.ar` y repetir la lista de verificación de voz (sin túnel).
Si al hablar sale «Error»/413: revisar el `client_max_body_size` de CloudPanel (punto 3 de «Antes de desplegar»).
Si sale 502/504: mirar los logs del backend y confirmar la `DEEPSEEK_API_KEY`.

### 4. Después de desplegar

- **Gasto:** la transcripción de DeepSeek cuesta unos US$ 0,12 por hora de audio a precio de lista (≈ US$ 0,26 cada 1.000 consultas de 8 s). Revisar el consumo en el panel de DeepSeek la primera semana y ajustar `VOZ_MAX_SEGUNDOS_DIA`.
- **Privacidad:** el sitio no guarda audios, pero la transcripción la hace DeepSeek. La documentación consultada no indica si ellos los retienen: confirmarlo antes de comprometerlo con la cooperativa, y mantener el aviso del primer uso.
- **Cuenta demo:** si el sitio queda público, cambiar las contraseñas `demo1234` de `admin` y de los socios de prueba.
- **Rollback:** `IMAGE_TAG=sha-<anterior> docker compose -f docker-compose.prod.yml up -d` (los tags `sha-…` se publican en cada build).
