import { For, Show, createSignal, onCleanup, onMount } from "solid-js";
import { CAROUSEL_SLIDES } from "../../data/siteContent";

export default function Carousel(props) {
  const [idx, setIdx] = createSignal(0);
  const [failed, setFailed] = createSignal({});
  let timer;

  onMount(() => {
    timer = setInterval(() => {
      setIdx((i) => (i + 1) % CAROUSEL_SLIDES.length);
    }, 5500);
  });
  onCleanup(() => clearInterval(timer));

  const slide = () => CAROUSEL_SLIDES[idx()];
  const n = CAROUSEL_SLIDES.length;

  function prev() {
    setIdx((i) => (i - 1 + n) % n);
  }

  function next() {
    setIdx((i) => (i + 1) % n);
  }

  function onBannerClick() {
    const action = slide().ctaAction;
    if (action === "scroll-packs") {
      document.getElementById("packs-internet")?.scrollIntoView({ behavior: "smooth", block: "start" });
      return;
    }
    if (action === "streaming") {
      props.onSelectServicio?.("streaming");
      return;
    }
    if (action === "open-chat") {
      props.onOpenChat?.();
    }
  }

  return (
    <section class="banner-carousel" aria-label="Carrusel institucional">
      <div class="banner-frame">
        <Show
          when={!failed()[slide().id]}
          fallback={<div class="banner-fallback">{slide().alt}</div>}
        >
          <button type="button" class="banner-hit" onClick={onBannerClick} aria-label={slide().alt}>
            <img
              src={slide().image}
              alt={slide().alt}
              class="banner-img"
              onError={() => setFailed((prev) => ({ ...prev, [slide().id]: true }))}
            />
          </button>
        </Show>

        <div class="banner-controls">
          <button type="button" class="hero-arrow" aria-label="Anterior" onClick={prev}>
            ‹
          </button>
          <button type="button" class="hero-arrow hero-arrow-next" aria-label="Siguiente" onClick={next}>
            ›
          </button>
        </div>
      </div>

      <div class="banner-dots">
        <For each={CAROUSEL_SLIDES}>
          {(_, i) => (
            <button
              type="button"
              class={`dot ${idx() === i() ? "active" : ""}`}
              aria-label={`Banner ${i() + 1}`}
              onClick={() => setIdx(i())}
            />
          )}
        </For>
      </div>
    </section>
  );
}
