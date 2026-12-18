# PROMPT — Crear el repo madre neutro

Pegá este documento completo en un agente de Cursor cuando quieras **armar** el repositorio madre (esqueleto sin datos de ningún negocio).

---

## Objetivo

Creá (o convertí el proyecto actual en) un **repositorio madre neutro y reutilizable**:

- Web app con **layout** (header + panel de contenido + chat sticky).
- **Agente IA** que interviene en la UX (cambia vistas, abre formularios, descarga archivos).
- Auth genérica con roles mínimos (`usuario` / `admin`, o `socio` / `admin` si el dominio lo justifica — documentar el nombre).
- **Cero** contenido de un negocio real (sin Merlo, sin teléfonos reales, sin servicios GNC/TV/turismo hardcodeados).
- Configuración del cliente vía `tenant/tenant.yaml` (en la madre solo el `.example`).

**No** es multi-tenant en una sola DB. Cada cliente = clone + su `tenant.yaml` + su base.

---

## Principios (obligatorios)

1. **Motor vs tenant**: el código del producto es estable; la identidad del cliente vive en configuración.
2. **Cero marca de demo de negocio**: placeholders genéricos (“Mi organización”, logo placeholder, colores neutros).
3. **Config central**: `tenant/tenant.example.yaml` es la plantilla; `tenant/tenant.yaml` se crea en la adaptación (gitignore).
4. **Feature flags**: módulos encendibles desde config; no borrar código por cliente.
5. **En adaptaciones**, el agente no reescribe tools ni schema; solo config, assets y `.env`.
6. Preferí refactor incremental si partís de un proyecto existente; no reescritura caótica.

---

## Qué debe incluir el motor (madre)

### UX / frontend
- Shell: header genérico + área de contenido + dock de chat.
- Home mínima: secciones **opcionales** según config (carousel vacío, grilla de servicios vacía, novedades vía API o empty state).
- Vistas genéricas que el chat puede abrir: `home`, `perfil`, `admin`, `nota`/`novedad`, y vistas de “servicio” dinámicas desde config.
- Branding desde settings: logo, colores CSS variables en runtime.
- Sin arrays hardcodeados de un cliente en `siteContent`.

### Backend / agente
- FastAPI (o stack equivalente del proyecto base).
- JWT + roles.
- Registry de tools + prompt **base genérico** + bloque `agent.context` inyectado desde tenant.
- Tools genéricas mínimas:
  - login / registro / perfil
  - cambiar vista (`mostrar_inicio`, etc.)
  - descargar archivo (patrón genérico)
  - formularios dinámicos
  - novedades (CRUD admin) si `features.news`
  - facturas / reclamos / comercios **solo si** el flag está on (pueden existir en código pero no registrarse si el flag es false)
- `GET /settings` (o `/api/settings`): org, branding, features, services, home — **sin secretos**.
- Seed: 1 admin + 1 usuario demo opcionales; **sin** novedades/comercios ficticios de un negocio.

### Infra
- Docker Compose, `.env.example`, uploads.
- `TENANT_CONFIG=tenant/tenant.yaml`.

### Docs (copiar desde este kit si aún no están)
- `docs/ADAPTAR.md`
- `docs/ARCHITECTURE.md`
- `docs/MODULES.md`
- `AGENTS.md`
- `tenant/tenant.example.yaml`

---

## Qué NO debe haber en la madre

- Nombre, lema, dirección, WhatsApp de un negocio real.
- Lista de servicios de un cliente (GNC, Merlo TV, sepelio, etc.).
- Prompt del sistema con datos institucionales de un cliente.
- Seed SQL / bootstrap con novedades o comercios de demo de un cliente.
- Fallback de contenido “de ejemplo” que sea de un negocio concreto.
- Ejemplo opcional: si querés conservar un cliente de referencia, va en `tenant/examples/cliente-demo.yaml` — **nunca** como default del código.

---

## Esquema de `tenant.example.yaml`

Usá como contrato el archivo `tenant/tenant.example.yaml` de este kit. El loader del backend y el frontend deben leer esos campos.

---

## Orden de trabajo sugerido

1. Copiar/asegurar docs del kit (`ADAPTAR`, `ARCHITECTURE`, `MODULES`, `AGENTS`, tenant example).
2. Backend: loader de tenant + `GET /settings` + prompt dinámico.
3. Frontend: boot desde settings + CSS vars + feature flags + empty states.
4. Quitar todo contenido de negocio hardcodeado.
5. Placeholders de assets (`logo-placeholder`, `bot-placeholder`).
6. Seed neutro.
7. Verificación: levantar stack, login demo, chat saluda con `{org.name}` del example, admin crea novedad si news=true.
8. Grep de marcas: no debe quedar el nombre de un negocio real en `src/` / `app/` (salvo docs/examples).

---

## Definición de hecho

- [ ] Repo clonable sin datos de un cliente real.
- [ ] Con `tenant.example.yaml` (o yaml mínimo) la app levanta.
- [ ] Un agente puede seguir `docs/ADAPTAR.md` fase 1 y completar un tenant sin tocar el motor.
- [ ] Features en `false` no aparecen en UI ni en tools del agente.
- [ ] README del producto explica: quick start + link a `ADAPTAR.md`.

---

## Mensaje de arranque sugerido (humano → agente)

> Seguí `PROMPT_CREAR_MADRE.md`. Creá / convertí este proyecto en repo madre neutro. Usá los archivos de `docs/` y `tenant/` de este kit. No dejes datos de ningún negocio en el código. Al terminar, listá qué archivos tocaste y cómo levantar el stack.
