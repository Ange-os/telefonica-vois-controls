import { For, createEffect, createSignal, onCleanup, onMount } from "solid-js";
import { PACKS_INTERNET, WHATSAPP_GENERAL } from "../../data/siteContent";

function PackStar(props) {
  return (
    <svg class="pack-star" viewBox="0 0 64 64" width="40" height="40" aria-hidden="true">
      <defs>
        <clipPath id={`pack-star-clip-${props.id}`}>
          <rect x="0" y="0" width="32" height="64" />
        </clipPath>
      </defs>
      <path
        class="pack-star-outline"
        d="M32 6l7.4 15.1L56 23.3l-12 11.7 2.8 16.5L32 43.6 17.2 51.5 20 35 8 23.3l16.6-2.2z"
        fill="none"
        stroke="currentColor"
        stroke-width="2.4"
        stroke-linejoin="round"
      />
      {props.stars === "half" && (
        <path
          d="M32 6l7.4 15.1L56 23.3l-12 11.7 2.8 16.5L32 43.6 17.2 51.5 20 35 8 23.3l16.6-2.2z"
          fill="currentColor"
          clip-path={`url(#pack-star-clip-${props.id})`}
        />
      )}
      {props.stars === "solid" && (
        <path
          d="M32 6l7.4 15.1L56 23.3l-12 11.7 2.8 16.5L32 43.6 17.2 51.5 20 35 8 23.3l16.6-2.2z"
          fill="currentColor"
        />
      )}
    </svg>
  );
}

function PackMb(props) {
  const [value, setValue] = createSignal(0);
  let started = false;
  let raf;

  createEffect(() => {
    if (!props.play || started) return;
    started = true;
    const start = performance.now();
    const duration = 2160;
    const to = props.target;

    function tick(now) {
      const t = Math.min(1, (now - start) / duration);
      const eased = 1 - Math.pow(1 - t, 3);
      setValue(Math.round(to * eased));
      if (t < 1) raf = requestAnimationFrame(tick);
    }
    raf = requestAnimationFrame(tick);
  });

  onCleanup(() => {
    if (raf) cancelAnimationFrame(raf);
  });

  return <p class="pack-mb">{value()} MB</p>;
}

function PackCard(props) {
  const [play, setPlay] = createSignal(false);
  let card;

  onMount(() => {
    const observer = new IntersectionObserver(
      (entries) => {
        const hit = entries[0];
        if (hit?.intersectionRatio >= 0.9) {
          setPlay(true);
          observer.disconnect();
        }
      },
      { threshold: [0.9] }
    );
    observer.observe(card);
    onCleanup(() => observer.disconnect());
  });

  return (
    <li ref={card} class={`pack-card pack-${props.pack.tier} ${props.pack.destacado ? "pack-destacado" : ""}`}>
      {props.pack.destacado && <span class="pack-ribbon">Más elegido</span>}
      <div class="pack-icon">
        <PackStar id={props.pack.id} stars={props.pack.stars} />
        <span class="pack-kicker">/ conexión /</span>
      </div>
      <h3 class="pack-name">{props.pack.nombre}</h3>
      <p class="pack-tagline">{props.pack.tagline}</p>
      <p class="pack-detalle">{props.pack.detalle}</p>
      <p class="pack-hasta">Hasta</p>
      <PackMb target={Number.parseInt(props.pack.mb, 10)} play={play()} />
      <button type="button" class="pack-cta" onClick={() => props.onContratar(props.pack)}>
        Contacto
      </button>
    </li>
  );
}

export default function PacksInternet() {
  function contratar(pack) {
    const url =
      `https://wa.me/${WHATSAPP_GENERAL}?text=` +
      encodeURIComponent(
        `Hola, quiero contratar el plan ${pack.nombre} (${pack.mb}) de la Cooperativa Telefónica Merlo.`
      );
    window.open(url, "_blank", "noopener,noreferrer");
  }

  return (
    <section class="home-block packs-block" id="packs-internet">
      <header class="home-block-head">
        <h2>Conexión que transforma tu día a día</h2>
        <p class="muted">
          Fibra óptica desde 2019. Tres planes — bronce, plata y oro. Al contratar te redirigimos a
          WhatsApp (2656 442919).
        </p>
      </header>
      <ul class="packs-grid">
        <For each={PACKS_INTERNET}>{(p) => <PackCard pack={p} onContratar={contratar} />}</For>
      </ul>
    </section>
  );
}
