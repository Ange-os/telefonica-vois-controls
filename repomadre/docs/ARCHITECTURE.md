# Arquitectura — Repo madre

## Idea

```
┌─────────────────────────────────────────────────────────┐
│                     REPO MADRE (motor)                  │
│  Layout · Chat · Tools · Auth · CRUD genéricos · API    │
└───────────────────────────┬─────────────────────────────┘
                            │ lee
                            ▼
┌─────────────────────────────────────────────────────────┐
│              tenant/tenant.yaml (cliente)               │
│  nombre · logo · colores · features · servicios ·       │
│  agent.context · seed                                   │
└───────────────────────────┬─────────────────────────────┘
                            │
          ┌─────────────────┼─────────────────┐
          ▼                 ▼                 ▼
     Frontend          Backend            Postgres
   (pinta UI)     (prompt + tools)      (DB propia)
```

- **Madre**: código reutilizable, sin marca de un negocio.
- **Tenant**: ficha del cliente. Se crea al adaptar (no va en el default del código).
- **Una DB por deploy/cliente** (no multi-tenant en una sola base).

## Flujo de runtime

1. Backend carga `TENANT_CONFIG` → `tenant.yaml`.
2. `GET /settings` expone org, branding, features, services, home (público, sin secretos).
3. Frontend al boot aplica logo, CSS variables y secciones según flags.
4. El agente usa `SYSTEM_PROMPT_BASE` (código) + `agent.context` (tenant).
5. Solo se registran tools de módulos con `features.* = true`.

## Capas

| Capa | Qué es | Quién lo toca |
|------|--------|----------------|
| Motor | Chat, layout, tools, auth, routers | Releases del producto |
| Tenant config | yaml + assets | Adaptación (humano + agente) |
| Datos | Postgres, uploads | Por cliente / entorno |
| Briefing | `BRIEFING.md` | Estado de la entrevista |

## UX base (siempre)

```
┌────────────────────────────┬──────────────────┐
│ Header [logo] [nav]        │                  │
├────────────────────────────┤  Chat asistente  │
│ Panel de contenido         │  (tools → UX)    │
│ (home / perfil / admin /…) │                  │
└────────────────────────────┴──────────────────┘
```

El chat **no es un widget aparte**: cambia el panel (vistas), pide formularios y puede disparar descargas.

## Qué vive dónde

| Dato | Dónde |
|------|--------|
| Nombre, lema, colores, logo | `tenant.yaml` + `public/assets` |
| Lista de servicios / slides | `tenant.yaml` |
| Horarios / WhatsApp para el bot | `agent.context` en yaml |
| Reglas de tools / auth | Código (motor) |
| Novedades publicadas | DB + admin CRUD |
| Usuarios, facturas, reclamos | DB (si features on) |
| API keys, JWT, DB URL | `.env` |

## Adaptación vs desarrollo

- **Adaptar cliente** → seguir `ADAPTAR.md` (solo config).
- **Mejorar producto** → cambiar motor en el repo madre y luego propagar a clones con disciplina (merge / cherry-pick / “solo config en el fork”).
