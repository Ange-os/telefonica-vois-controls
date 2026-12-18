# Cómo probar este kit (sin código todavía)

## 1. Copiar la carpeta

```bat
xcopy /E /I d:\Proyecode\TELEFONICA\repomadre d:\Proyecode\mi-app-madre
```

O en PowerShell:

```powershell
Copy-Item -Recurse d:\Proyecode\TELEFONICA\repomadre d:\Proyecode\mi-app-madre
```

## 2. Abrir en Cursor

Abrí `d:\Proyecode\mi-app-madre` como carpeta del proyecto.

## 3. Crear el esqueleto

Agente nuevo → pegá `PROMPT_CREAR_MADRE.md` → pedí que genere el código del motor neutro (FastAPI + front + Docker) siguiendo esos docs.

Si preferís partir de TELEFONICA: abrí una **copia** de TELEFONICA, meté adentro estos archivos del kit, y pedí neutralizar según el prompt.

## 4. Adaptar un cliente de prueba

Cuando el motor exista:

```text
Seguí docs/ADAPTAR.md — modo entrevista, fase 1.
```

Respondé nombre, logo placeholder, un color, módulos mínimos.  
Deberías terminar con `tenant/tenant.yaml` lleno y la app mostrando ese nombre.

## 5. Checklist mental

| Pregunta | Respuesta esperada |
|----------|--------------------|
| ¿Hay Merlo u otro negocio en el código madre? | No |
| ¿Dónde está el nombre del cliente? | `tenant/tenant.yaml` |
| ¿Qué hace ADAPTAR.md? | El agente te pregunta y completa el yaml |
| ¿Qué es tenant.yaml? | La ficha del negocio de **este** deploy |

## Simulación rápida (sin código)

Imaginá la entrevista:

1. Nombre → `Cooperativa Ejemplo`
2. Logo → placeholder
3. Color → `#0b2a5b`
4. Módulos → solo auth + news
5. WhatsApp → `54911...`
6. Checkpoint → home dice “Cooperativa Ejemplo”, chat saluda con ese nombre

Todo eso vivió en el yaml; el layout/chat no se reescribió.
