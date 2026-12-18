# ADAPTAR — Onboarding conversacional del tenant

Guion para **agentes de IA**. Cuando un humano clona el repo madre, el agente **entrevista**, **persiste** y **configura** sin reescribir el motor.

## Modo de uso

Al iniciar, el agente debe:

1. Leer `tenant/tenant.example.yaml`, `docs/MODULES.md` y `AGENTS.md`.
2. Preguntar: **"¿Empezamos fase 1 (base) o continuamos una adaptación existente?"**
3. Si existe `tenant/tenant.yaml`, leerlo y continuar desde campos incompletos.
4. Ir guardando en `tenant/tenant.yaml` y `tenant/BRIEFING.md`.
5. **No modificar el motor** salvo bug evidente.

---

## Reglas del agente

### Hacer
- Preguntar de a **una cosa** (o un bloque corto).
- Ofrecer **opciones cerradas** cuando se pueda.
- Usar **defaults** si el humano no sabe (y decirlo).
- **Resumen + confirmación** antes de escribir muchos archivos.
- Al fin de fase 1: **checklist de prueba**.

### No hacer
- Reescribir tools, auth, schema SQL o routers base.
- Hardcodear el nombre del cliente en componentes.
- Inventar logos: pedir archivo o usar placeholder.
- Activar módulos sin confirmar.
- Copiar contenido de otro cliente sin permiso.

### Archivos editables
- `tenant/tenant.yaml`
- `tenant/BRIEFING.md`
- `.env` (desde `.env.example`)
- `public/assets/**`
- Seed opcional solo si el humano lo pide

### Archivos prohibidos (adaptación normal)
- `backend/app/agente/tools/**`
- `backend/scripts/init_db.sql`
- JWT / `deps.py` / seguridad
- Docker/CI salvo variables de entorno

---

## Fase 1 — Base (MVP)

**Objetivo:** sitio que levanta con identidad mínima: home, chat, login, admin de novedades (si aplica).

Parar cuando el humano pueda: ver home → abrir chat → login admin → (opcional) publicar una novedad.

### P1 — Identidad
**Pregunta:** ¿Nombre oficial de la organización?  
→ `org.name`

**Pregunta:** ¿Slug corto? (ej. `coop-ejemplo`)  
→ `org.slug`

**Pregunta:** ¿Lema? (opcional)  
→ `org.tagline`

### P2 — Tipo / preset de módulos
**Pregunta:** ¿Qué tipo es?
- A) Cooperativa telecom / servicios
- B) Mutual / afiliados
- C) ISP / internet
- D) Solo web + chat (mínimo)
- E) Otro

**Acción:** sugerir `features` (el humano confirma). Ver tabla en `docs/MODULES.md`.

### P3 — Branding
**Pregunta:** ¿Logo? (archivo o “placeholder”)  
→ `public/assets/logo.png` / `branding.logo`

**Pregunta:** ¿Color principal y acento? (hex o “default”)  
→ `branding.colors.*`

**Pregunta:** ¿Imagen del bot? (opcional)  
→ `branding.bot`

### P4 — Contacto mínimo
**Pregunta:** Teléfono / WhatsApp  
→ `contact.phone`, `contact.whatsapp`

**Pregunta:** Dirección y horario  
→ `contact.address`, `contact.hours`

### P5 — Entorno
**Pregunta:** ¿Solo local o también producción?  
→ `.env`: `DATABASE_URL`, `JWT_SECRET`, `CORS_ORIGINS`, `TENANT_CONFIG`

### P6 — Usuarios iniciales
**Pregunta:** ¿Crear admin + usuario demo? (sí en dev)  
→ `seed.*`

### P7 — Home mínima
**Pregunta:** ¿Qué secciones en home?  
Checklist: carousel, servicios, novedades, institucional, ubicación  
→ `pages.home.sections.*`

**Pregunta:** ¿0–3 servicios para el MVP? (resto fase 2)  
→ primeras entradas en `services[]`

### P8 — Agente
**Pregunta:** ¿Qué debe saber el asistente sí o sí?  
→ `agent.context` (solo hechos; no inventar)

**Pregunta:** ¿Saludo?  
→ `agent.greeting` (usar `{org.name}`)

### Checkpoint fase 1

1. Escribir `tenant/tenant.yaml` + `tenant/BRIEFING.md`.
2. Pedir: levantar stack (`docker compose up` o equivalente).
3. Checklist:
   - [ ] Home con nombre y logo
   - [ ] Chat saluda
   - [ ] Login admin
   - [ ] (Si news) crear novedad y verla
   - [ ] Módulos off no aparecen
4. Preguntar: ¿fase 2 ahora o probar primero?

---

## Fase 2 — Detalle

Leer `BRIEFING.md` → sección pendiente. Un bloque por sesión:

| Bloque | Destino |
|--------|---------|
| B1 Servicios | `services[]` |
| B2 Carousel | `home.carousel[]` |
| B3 Institucional | `home.institutional` |
| B4 Packs / planes | `home.packs_internet[]` si flag |
| B5 Turismo / streaming / guía | solo si flags |
| B6 FAQs agente | ampliar `agent.context` |
| B7 Contenido inicial | seed o admin vacío |
| B8 Producción | dominio, CORS, secrets |

Marcar cada bloque ✅ en `BRIEFING.md`.

---

## Formato de `tenant/BRIEFING.md`

```markdown
# Briefing — {org.name}

Estado: fase 1 completa | fase 2 en curso
Última sesión: YYYY-MM-DD

## Completado
- [x] Identidad
- [x] Features: ...
- [ ] Servicios (0/N)

## Pendiente fase 2
- ...

## Notas del humano
- ...
```

Plantilla: `tenant/BRIEFING.example.md`.

---

## Defaults si el humano no sabe

- Logo/bot: placeholders del repo.
- Colores: los de `tenant.example.yaml`.
- MVP servicios: uno genérico “Atención” o lista vacía.
- `agent.context`: contacto + horario.
- Seed demo: sí en dev; en prod solo con confirmación.

---

## Criterio de éxito

- Cero referencias a un cliente anterior en el código.
- Todo lo específico está en `tenant.yaml`, assets y `.env`.
- `git diff` frente a la madre ≈ solo config/assets/env.
