# Módulos y feature flags

Catálogo de lo que el **motor** puede ofrecer. En la adaptación se **enciende/apaga**; no se inventa código nuevo.

## Tabla de módulos

| Módulo | Flag `features.*` | Tablas típicas | UI | Admin | Tools / vistas |
|--------|-------------------|----------------|----|-------|----------------|
| Auth | `auth` | usuarios/socios | login, registro, perfil | — | login, registro, perfil |
| Facturación | `billing` | cuentas, facturas | saldo, listado, descarga | — | saldo, facturas, pago, download |
| Reclamos | `claims` | reclamos | form socio | lista | form reclamo, admin reclamos |
| Comercios / guía | `merchants` | comercios | guía | aprobar/rechazar | buscar, registrar |
| Novedades | `news` | novedades | home + nota | CRUD + upload | opcional abrir nota |
| Turismo | `tourism` | (config o DB) | grilla viajes | — | `mostrar_viajes` |
| Streaming | `streaming` | (config) | player / canal | — | `mostrar_streaming` |
| Packs internet | `packs_internet` | (config) | sección packs | — | scroll / FAQ planes |
| Bloque institucional | `institutional_block` | (config) | home | — | — |

Flags en `false` → no mostrar en nav/home, no registrar tools, empty state o sección omitida.

## Presets (sugeridos en entrevista fase 1)

| Preset | auth | billing | claims | merchants | news | tourism | streaming | packs |
|--------|------|---------|--------|-----------|------|---------|-----------|-------|
| D Solo web+chat | ✓ | — | — | — | opcional | — | — | — |
| C ISP | ✓ | ✓ | ✓ | — | ✓ | — | — | ✓ |
| B Mutual | ✓ | ✓ | ✓ | opcional | ✓ | — | — | — |
| A Coop telecom | ✓ | ✓ | ✓ | ✓ | ✓ | opcional | opcional | ✓ |

## Roles mínimos

| Rol | Puede |
|-----|--------|
| `socio` / `usuario` | Perfil, facturas/reclamos propios (si flags), chat |
| `admin` | Secciones admin según `admin.sections.*` |

Extender roles solo con cambio de motor (no en ADAPTAR normal).

## Admin sections

```yaml
admin:
  sections:
    news: true
    claims: true
    merchants: true
```

Si el flag de módulo está off, la sección admin también off.

## Home sections

```yaml
pages:
  home:
    enabled: true
    sections:
      carousel: true
      services_grid: true
      news: true
      institutional: true
      location: true
      benefits_banner: false
```

## Motor mínimo vs módulos opcionales

**Siempre en la madre (estructura):**
- Layout + chat + cambio de vista
- Auth (aunque un tenant pueda no usarla en el futuro, el código existe)
- Patrón download desde chat
- Formularios dinámicos
- Settings API

**Opcionales por flag:** billing, claims, merchants, news UI, tourism, streaming, packs.

La madre puede traer el código de módulos opcionales **apagados por default** en `tenant.example.yaml`.
