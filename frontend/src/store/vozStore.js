import { createStore } from "solid-js/store";

const KEY = "coop_voz_silencio";

function leerSilencio() {
  try {
    return localStorage.getItem(KEY) === "1";
  } catch {
    return false;
  }
}

// estado: inactivo | escuchando | pensando | hablando
const [vozState, setVozState] = createStore({
  estado: "inactivo",
  nivel: 0,
  silenciado: leerSilencio(),
  avisado: false,
});

export function setEstadoVoz(estado) {
  setVozState("estado", estado);
}

export function setNivelVoz(nivel) {
  setVozState("nivel", nivel);
}

export function toggleSilencio() {
  const v = !vozState.silenciado;
  setVozState("silenciado", v);
  try {
    localStorage.setItem(KEY, v ? "1" : "0");
  } catch {
    /* sin storage */
  }
  return v;
}

export function marcarAvisado() {
  setVozState("avisado", true);
}

export { vozState };
