import { For, Show, createSignal, onCleanup, onMount } from "solid-js";
import { NOVEDADES } from "../../data/siteContent";
import { listNovedades } from "../../services/api";
import NovedadCover from "../Layout/NovedadCover";

function excerpt(texto, max = 140) {
  const t = (texto || "").trim();
  if (t.length <= max) return t;
  return `${t.slice(0, max).trim()}…`;
}

function formatFecha(fecha) {
  if (!fecha) return "";
  const d = new Date(`${fecha}T00:00:00`);
  if (Number.isNaN(d.getTime())) return fecha;
  return d.toLocaleDateString("es-AR", { day: "numeric", month: "long", year: "numeric" });
}

export default function Novedades(props) {
  const [items, setItems] = createSignal(NOVEDADES);
  const [idx, setIdx] = createSignal(0);
  const [visible, setVisible] = createSignal(3);

  const maxIdx = () => Math.max(0, items().length - visible());

  function prev() {
    setIdx((i) => Math.max(0, i - 1));
  }

  function next() {
    setIdx((i) => Math.min(maxIdx(), i + 1));
  }

  onMount(async () => {
    const mq = window.matchMedia("(max-width: 860px)");
    const sync = () => setVisible(mq.matches ? 1 : 3);
    sync();
    mq.addEventListener("change", sync);
    onCleanup(() => mq.removeEventListener("change", sync));

    const timer = setInterval(() => {
      setIdx((i) => (i >= maxIdx() ? 0 : i + 1));
    }, 7000);
    onCleanup(() => clearInterval(timer));

    try {
      const data = await listNovedades();
      if (Array.isArray(data) && data.length) setItems(data);
    } catch {
      /* fallback local */
    }
  });

  return (
    <section class="home-block novedades-block" id="novedades">
      <header class="home-block-head">
        <h2>Novedades</h2>
        <p class="muted">Enterate de lo que pasa en la cooperativa. Tocá una nota para leerla completa.</p>
      </header>

      <div class="novedades-carousel">
        <button type="button" class="hero-arrow novedades-arrow" aria-label="Anterior" onClick={prev}>
          ‹
        </button>
        <div class="novedades-viewport">
          <ul class="novedades-track" style={{ "--i": idx() }}>
            <For each={items()}>
              {(n) => (
                <li class="novedad-card">
                  <button type="button" class="novedad-hit" onClick={() => props.onOpenNota?.(n)}>
                    <NovedadCover imagen={n.imagen} />
                    <div class="novedad-body">
                      <time>{formatFecha(n.fecha)}</time>
                      <strong>{n.titulo}</strong>
                      <p>{excerpt(n.texto)}</p>
                      <span class="novedad-more">Leer más</span>
                    </div>
                  </button>
                </li>
              )}
            </For>
          </ul>
        </div>
        <button
          type="button"
          class="hero-arrow hero-arrow-next novedades-arrow"
          aria-label="Siguiente"
          onClick={next}
        >
          ›
        </button>
      </div>

      <Show when={items().length > visible()}>
        <div class="novedades-dots">
          <For each={Array.from({ length: maxIdx() + 1 })}>
            {(_, i) => (
              <button
                type="button"
                class={`dot ${idx() === i() ? "active" : ""}`}
                aria-label={`Grupo ${i() + 1}`}
                onClick={() => setIdx(i())}
              />
            )}
          </For>
        </div>
      </Show>
    </section>
  );
}
