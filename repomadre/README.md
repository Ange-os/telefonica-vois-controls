# Kit — Repo madre neutro

Carpeta lista para **copiar** y usarla como base de un proyecto nuevo (plantilla web + chat/agente + UX).

No es el código de la app todavía: es el **manual + config + prompt** para armar un repo madre sin datos de ningún negocio.

## Cómo usarlo

### Opción A — Nuevo proyecto desde cero

1. Copiá toda la carpeta `repomadre` a otro directorio, por ejemplo:
   ```
   d:\Proyecode\mi-app-madre\
   ```
2. Abrí ese directorio en Cursor.
3. Abrí un agente nuevo y pegá el contenido de `PROMPT_CREAR_MADRE.md`.
4. Pedile: *“Creá el esqueleto del repo madre siguiendo este prompt y los docs de esta carpeta.”*
5. Cuando el esqueleto exista, usá `docs/ADAPTAR.md` para adaptar a un cliente (entrevista fase 1 / fase 2).

### Opción B — Partir del proyecto TELEFONICA

1. Cloná o copiá TELEFONICA a otro directorio.
2. Copiá dentro el contenido de `repomadre/` (docs, tenant, AGENTS.md, prompt).
3. En Cursor: *“Seguí PROMPT_CREAR_MADRE.md: neutralizá Merlo y convertí esto en repo madre.”*

### Opción C — Solo adaptar un cliente (cuando la madre ya exista)

1. Cloná el repo madre.
2. En Cursor: *“Seguí docs/ADAPTAR.md — modo entrevista, fase 1.”*
3. Respondé las preguntas; el agente completa `tenant/tenant.yaml`.

## Contenido de esta carpeta

| Archivo / carpeta | Para qué sirve |
|-------------------|----------------|
| `PROMPT_CREAR_MADRE.md` | Prompt para **construir** el repo neutro |
| `AGENTS.md` | Reglas cortas para agentes en Cursor |
| `docs/ADAPTAR.md` | Guion de entrevista (fase 1 base → fase 2 detalle) |
| `docs/ARCHITECTURE.md` | Motor vs config vs DB |
| `docs/MODULES.md` | Catálogo de módulos y feature flags |
| `tenant/tenant.example.yaml` | Plantilla vacía de configuración del cliente |
| `tenant/BRIEFING.example.md` | Plantilla del resumen de la entrevista |
| `.gitignore.madre` | Sugerencia de ignore para el repo madre |

## Idea en una frase

- **Madre** = layout + chat + agente + tools genéricas (sin logo ni textos de un negocio).
- **`tenant.yaml`** = ficha del cliente (se llena en la adaptación).
- **`ADAPTAR.md`** = el agente te pregunta y completa esa ficha.
