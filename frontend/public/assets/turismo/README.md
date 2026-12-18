# Imágenes de turismo

Cada paquete tiene su carpeta bajo `frontend/public/assets/turismo/`.  
El **nombre de la carpeta** debe coincidir con el `slug` en la base de datos.

Ejemplo actual:

```
turismo/
  Aruba-2027/portada.jpg
  SALVADOR-DE-BAHÍA-2026/portada.jpg
  Florianópolis-2026-2027/portada.png
  Camboriú-2026-2027/portada.jpg
  Punta-Cana+Bayahibe-2026/portada.png
```

- **portada** — card del listado y foto principal del detalle (`.jpg`, `.png` o `.jpeg`).
- **1.jpg … 3.jpg** — miniaturas del detalle (también admite `.jpeg` / `.png`).

Si falta un archivo, la UI prueba otras extensiones y luego usa `/assets/servicios/turismo.png`.

Al cargar un paquete desde el panel admin, usá el mismo nombre de carpeta en el campo **slug**.
