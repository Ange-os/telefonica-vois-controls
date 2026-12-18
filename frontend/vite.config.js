import { defineConfig } from "vite";
import solid from "vite-plugin-solid";

const proxyTarget = process.env.VITE_PROXY_TARGET || "http://localhost:8000";
const proxy = { target: proxyTarget, changeOrigin: true };

// Vite 6 rechaza hosts desconocidos: se habilitan los dominios de los túneles HTTPS más comunes
// (para probar el micrófono desde el celular). Extra: VITE_ALLOWED_HOSTS=host1,host2
const allowedHosts = [
  ".trycloudflare.com",
  ".ngrok-free.app",
  ".ngrok.app",
  ".ngrok.io",
  ".loca.lt",
  ...(process.env.VITE_ALLOWED_HOSTS || "").split(",").map((h) => h.trim()).filter(Boolean),
];

export default defineConfig({
  plugins: [solid()],
  server: {
    host: "0.0.0.0",
    port: 5173,
    allowedHosts,
    proxy: {
      "/auth": proxy,
      "/user": proxy,
      "/agente": proxy,
      "/reclamos": proxy,
      "/comercios": proxy,
      "/guia": proxy,
      "/viajes": proxy,
      "/novedades": proxy,
      "/admin": proxy,
      "/media": proxy,
      "/health": proxy,
    },
  },
});
