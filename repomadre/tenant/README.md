# Tenant — configuración del cliente

| Archivo | Rol |
|---------|-----|
| `tenant.example.yaml` | Plantilla versionada (madre) |
| `tenant.yaml` | Cliente real — **crear en adaptación**, no commitear |
| `BRIEFING.example.md` | Plantilla del resumen de entrevista |
| `BRIEFING.md` | Estado de la adaptación — **crear en entrevista** |

```bash
cp tenant/tenant.example.yaml tenant/tenant.yaml
cp tenant/BRIEFING.example.md tenant/BRIEFING.md
```

Luego: en Cursor, *“Seguí docs/ADAPTAR.md fase 1”*.
