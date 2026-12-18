import { clearAuth, getToken, setToken } from "./auth";

const API_URL = import.meta.env.VITE_API_URL || "";

export function apiUrl(path) {
  return `${API_URL}${path}`;
}

async function request(path, { method = "GET", body, token, auth = false } = {}) {
  const headers = { "Content-Type": "application/json" };
  const t = token ?? (auth ? getToken() : null);
  if (t) headers.Authorization = `Bearer ${t}`;

  const res = await fetch(`${API_URL}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  if (res.status === 401 && auth) {
    clearAuth();
  }

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const detail = data.detail || res.statusText || "Error de API";
    throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
  }
  return data;
}

export function login(nro_socio, password) {
  return request("/auth/login", {
    method: "POST",
    body: { nro_socio, password },
  }).then((data) => {
    setToken(data.access_token);
    return data;
  });
}

export function getMe() {
  return request("/user/me", { auth: true });
}

export function getSaldo() {
  return request("/user/saldo", { auth: true });
}

export function getFacturas() {
  return request("/user/facturas", { auth: true });
}

export function getMisReclamos() {
  return request("/user/reclamos", { auth: true });
}

export function listGuiaContactos(q) {
  const qs = q ? `?q=${encodeURIComponent(q)}` : "";
  return request(`/guia/contactos${qs}`);
}

/** @deprecated usar listGuiaContactos */
export function listComercios(q) {
  return listGuiaContactos(q);
}

export function listViajes() {
  return request("/viajes");
}

export function getViaje(id) {
  return request(`/viajes/${id}`);
}

export function adminGuiaContactos() {
  return request("/admin/guia/contactos", { auth: true });
}

export function adminCrearGuiaContacto(body) {
  return request("/admin/guia/contactos", { method: "POST", auth: true, body });
}

export function adminViajes() {
  return request("/admin/viajes", { auth: true });
}

export function adminCrearViaje(body) {
  return request("/admin/viajes", { method: "POST", auth: true, body });
}

export function chatAgente(mensaje, token, vista_actual, extra = {}) {
  const body = { mensaje, token: token ?? getToken(), ...extra };
  if (vista_actual) body.vista_actual = vista_actual;
  return request("/agente/chat", { method: "POST", body });
}

/** Envía el WAV crudo; el servidor lo transcribe y lo descarta (no se guarda). */
export async function enviarVoz(wavBlob) {
  const res = await fetch(`${API_URL}/agente/voz`, {
    method: "POST",
    headers: { "Content-Type": "audio/wav" },
    body: wavBlob,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || "No pude procesar el audio.");
  return data;
}

export function borrarMemoriaChat() {
  return request("/agente/memoria", { method: "DELETE", auth: true });
}

export function adminMetricas(dias = 30) {
  return request(`/admin/metricas?dias=${dias}`, { auth: true });
}

export function adminReclamos() {
  return request("/admin/reclamos", { auth: true });
}

export function listNovedades() {
  return request("/novedades");
}

export function getNovedad(id) {
  return request(`/novedades/${id}`);
}

export function adminSubirImagenNovedad(file) {
  const form = new FormData();
  form.append("archivo", file);
  const headers = {};
  const t = getToken();
  if (t) headers.Authorization = `Bearer ${t}`;
  return fetch(`${API_URL}/admin/novedades/imagen`, {
    method: "POST",
    headers,
    body: form,
  }).then(async (res) => {
    if (res.status === 401) clearAuth();
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      const detail = data.detail || res.statusText || "No se pudo subir la imagen";
      throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
    }
    return data;
  });
}

export function adminCrearNovedad({ titulo, texto, fecha, imagen }) {
  return request("/admin/novedades", {
    method: "POST",
    auth: true,
    body: { titulo, texto, fecha, imagen },
  });
}

export function adminActualizarNovedad(id, { titulo, texto, fecha, imagen }) {
  return request(`/admin/novedades/${id}`, {
    method: "PUT",
    auth: true,
    body: { titulo, texto, fecha, imagen },
  });
}

export function adminNovedades() {
  return request("/admin/novedades", { auth: true });
}

export function boletaUrl(facturaId) {
  return apiUrl(`/user/facturas/${facturaId}/boleta`);
}

export { setToken, getToken, clearAuth };
