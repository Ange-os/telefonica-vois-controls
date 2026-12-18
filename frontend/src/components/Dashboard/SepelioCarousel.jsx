import { For, Show, createSignal, onCleanup, onMount } from "solid-js";
import { SERVICIO_PAGINAS } from "../../data/siteContent";

const ROTATE_MS = 18000;
const EXTS = [".jpg", ".jpeg", ".png", ".webp"];

function GalleryImg(props) {
  const match = String(props.src).match(/^(.*?)(\.(png|jpe?g|webp))?$/i);
  const base = match ? match[1] : props.src;
  const given = match?.[2]?.toLowerCase() || ".jpg";
  const order = [given, ...EXTS.filter((e) => e !== given)];
  let i = 0;

  return (
    <img
      src={`${base}${order[0]}`}
      alt=""
      onError={(e) => {
        i += 1;
        if (i < order.length) e.currentTarget.src = `${base}${order[i]}`;
      }}
    />
  );
}

export default function SepelioCarousel() {
  const cards = () => SERVICIO_PAGINAS.sepelio.cards || [];
  const [idx, setIdx] = createSignal(0);
  let timer;

  const n = () => cards().length;
  const card = () => cards()[idx()] || {};

  function go(i) {
    setIdx(((i % n()) + n()) % n());
  }

  function restart() {
    if (timer) clearInterval(timer);
    timer = setInterval(() => go(idx() + 1), ROTATE_MS);
  }

  function prev() {
    go(idx() - 1);
    restart();
  }

  function next() {
    go(idx() + 1);
    restart();
  }

  onMount(() => {
    restart();
    onCleanup(() => clearInterval(timer));
  });

  return (
    <div class="sepelio-carousel" aria-label="Información del servicio de sepelio">
      <div class="sepelio-carousel-nav">
        <button type="button" class="hero-arrow" aria-label="Anterior" onClick={prev}>
          ‹
        </button>
        <article class="sepelio-card" aria-live="polite">
          <h2>{card().titulo}</h2>
          <Show when={card().texto}>
            <p class="lead">{card().texto}</p>
          </Show>
          <Show when={card().lista?.length}>
            <ul>
              <For each={card().lista}>{(item) => <li>{item}</li>}</For>
            </ul>
          </Show>
          <Show when={card().imagenes?.length}>
            <ul class="sepelio-gallery">
              <For each={card().imagenes}>
                {(src) => (
                  <li>
                    <GalleryImg src={src} />
                  </li>
                )}
              </For>
            </ul>
          </Show>
        </article>
        <button type="button" class="hero-arrow hero-arrow-next" aria-label="Siguiente" onClick={next}>
          ›
        </button>
      </div>
      <div class="banner-dots sepelio-dots">
        <For each={cards()}>
          {(c, i) => (
            <button
              type="button"
              class={`dot ${idx() === i() ? "active" : ""}`}
              aria-label={c.titulo}
              onClick={() => {
                go(i());
                restart();
              }}
            />
          )}
        </For>
      </div>
    </div>
  );
}
