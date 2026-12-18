// Síntesis de voz del navegador (gratis, sin archivos). Prioriza español rioplatense.

let desbloqueado = false;

export function soportaHabla() {
  return typeof window !== "undefined" && "speechSynthesis" in window;
}

/** Llamar dentro del toque del usuario: Safari/iOS exige un gesto para poder hablar después. */
export function desbloquearHabla() {
  if (!soportaHabla() || desbloqueado) return;
  const u = new SpeechSynthesisUtterance(" ");
  u.volume = 0;
  window.speechSynthesis.speak(u);
  desbloqueado = true;
}

function elegirVoz() {
  const voces = window.speechSynthesis.getVoices();
  for (const pref of ["es-AR", "es-419", "es-MX", "es-US", "es-ES", "es"]) {
    const v = voces.find((x) => x.lang?.replace("_", "-").toLowerCase().startsWith(pref.toLowerCase()));
    if (v) return v;
  }
  return null;
}

function limpiar(texto) {
  return String(texto || "")
    .replace(/https?:\/\/\S+/g, "")
    .replace(/[*_`#>•·]+/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

export function callar() {
  if (soportaHabla()) window.speechSynthesis.cancel();
}

/** Devuelve una promesa que se resuelve al terminar de hablar (o al interrumpirse). */
export function hablar(texto) {
  return new Promise((resolve) => {
    const limpio = limpiar(texto);
    if (!soportaHabla() || !limpio) return resolve();
    callar();
    const u = new SpeechSynthesisUtterance(limpio);
    const voz = elegirVoz();
    if (voz) u.voice = voz;
    u.lang = voz?.lang || "es-AR";
    u.rate = 1;
    u.onend = u.onerror = () => resolve();
    window.speechSynthesis.speak(u);
  });
}
