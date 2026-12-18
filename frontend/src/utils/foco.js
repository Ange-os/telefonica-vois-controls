// Resalta una parte de la página cuando el agente la señala.
const CLASE = "foco-agente";
let limpiar = null;

export function enfocar(id, { duracionMs = 4500, intentos = 20 } = {}) {
  if (!id) return;
  clearTimeout(limpiar);
  document.querySelectorAll(`.${CLASE}`).forEach((el) => el.classList.remove(CLASE));

  // La vista puede estar renderizándose todavía: se espera a que exista el elemento
  let n = 0;
  const buscar = () => {
    const el = document.getElementById(id);
    if (!el) {
      if (++n < intentos) setTimeout(buscar, 100);
      return;
    }
    el.scrollIntoView({ behavior: "smooth", block: "start" });
    el.classList.add(CLASE);
    limpiar = setTimeout(() => el.classList.remove(CLASE), duracionMs);
  };
  buscar();
}
