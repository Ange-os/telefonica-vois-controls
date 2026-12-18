import { boletaUrl, getToken } from "../services/api";

function safeName(value) {
  return String(value || "boleta")
    .replace(/[^\w.-]+/g, "_")
    .replace(/_+/g, "_")
    .slice(0, 60);
}

/** Descarga la boleta como archivo HTML (sin abrir print). */
export async function downloadBoletaFile(facturaId, periodo) {
  const token = getToken();
  const url = boletaUrl(facturaId);
  const res = await fetch(url, { headers: { Authorization: `Bearer ${token}` } });
  if (!res.ok) throw new Error("No se pudo descargar la boleta");
  const html = await res.text();
  const blob = new Blob([html], { type: "text/html;charset=utf-8" });
  const href = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = href;
  a.download = `boleta-${safeName(periodo || facturaId)}.html`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(href), 1500);
  return true;
}

/** @deprecated alias — ahora descarga archivo, no imprime */
export async function openBoletaAndPrint(facturaId, periodo) {
  return downloadBoletaFile(facturaId, periodo);
}

/** Descarga varias boletas pendientes como archivos. */
export async function descargarBoletasPendientes(ids, metaById = {}) {
  const list = (ids || []).filter(Boolean);
  if (!list.length) return { ok: false, count: 0 };

  for (let i = 0; i < list.length; i++) {
    const id = list[i];
    const periodo = metaById[id]?.periodo;
    await downloadBoletaFile(id, periodo);
    if (i < list.length - 1) {
      await new Promise((r) => setTimeout(r, 250));
    }
  }
  return { ok: true, count: list.length };
}
