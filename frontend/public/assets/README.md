# Assets de marca — Cooperativa Telefónica Merlo

Copiá tus archivos con **estos nombres exactos**:

```
frontend/public/assets/
├── logo.png                 ← logo del header
├── bot.png                  ← ícono FAB abrir/cerrar chat
├── carousel/
│   ├── slide-1.png
│   ├── slide-2.png
│   └── slide-3.png
└── servicios/               ← una imagen por servicio (hover + página)
    ├── telefonia.png
    ├── internet.png
    ├── television.png
    ├── gnc.png
    ├── gas.png
    ├── merlo_tv.png
    ├── turismo.png
    └── sepelio.png
```

El carrusel muestra **solo los banners** (PNG completos).

Si usás Docker, hace falta el volumen `./frontend/public:/app/public` (ya está en `docker-compose.yml`). Reiniciá:

```bat
docker compose up -d frontend
```

Verificación: http://localhost:5173/assets/logo.png
