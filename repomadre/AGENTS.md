# Agentes — Repo madre

## Cuando el humano pide adaptar un cliente

1. Leé y seguí **`docs/ADAPTAR.md`**.
2. Modo por defecto: **entrevista fase 1** → checkpoint → **fase 2**.
3. Persistí respuestas en `tenant/tenant.yaml` y `tenant/BRIEFING.md`.
4. **No** reescribas el motor (tools, auth, schema SQL, routers base).

## Cuando el humano pide crear / neutralizar la madre

1. Seguí **`PROMPT_CREAR_MADRE.md`**.
2. Objetivo: cero datos de un negocio real; solo estructura + placeholders.
3. La identidad del cliente vive en `tenant/` y `public/assets/`, no en componentes hardcodeados.

## Zonas

| Permitido en adaptación | Prohibido en adaptación normal |
|-------------------------|--------------------------------|
| `tenant/tenant.yaml` | `backend/app/agente/tools/**` |
| `tenant/BRIEFING.md` | `backend/scripts/init_db.sql` |
| `public/assets/**` | JWT / `deps.py` / seguridad |
| `.env` (desde example) | Reescribir layout/chat “por cliente” |

## Referencias

- Arquitectura: `docs/ARCHITECTURE.md`
- Módulos: `docs/MODULES.md`
- Config ejemplo: `tenant/tenant.example.yaml`
