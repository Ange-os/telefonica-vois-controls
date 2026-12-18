import { For } from "solid-js";
import { COOPERATIVA_INFO } from "../../data/siteContent";

function IconMision() {
  return (
    <svg viewBox="0 0 48 48" width="48" height="48" aria-hidden="true">
      <circle cx="24" cy="24" r="18" fill="none" stroke="currentColor" stroke-width="2.4" />
      <circle cx="24" cy="24" r="11" fill="none" stroke="currentColor" stroke-width="2.2" />
      <circle cx="24" cy="24" r="4" fill="currentColor" />
    </svg>
  );
}

function IconVision() {
  return (
    <svg viewBox="0 0 48 48" width="48" height="48" aria-hidden="true">
      <path
        d="M24 8c.8 6 3.2 9.5 8 12-4.8 2.5-7.2 6-8 12-.8-6-3.2-9.5-8-12 4.8-2.5 7.2-6 8-12z"
        fill="currentColor"
      />
      <circle cx="24" cy="24" r="3.2" fill="#fff" />
    </svg>
  );
}

function IconValores() {
  return (
    <svg viewBox="0 0 48 48" width="48" height="48" aria-hidden="true">
      <path
        d="M14 22c0-3.4 2.5-6 5.6-6 1.8 0 3.4.9 4.4 2.3 1-1.4 2.6-2.3 4.4-2.3 3.1 0 5.6 2.6 5.6 6 0 6.2-10 12.2-10 12.2S14 28.2 14 22z"
        fill="currentColor"
      />
      <path
        d="M16 34c2.2 2.4 5.6 4 8 4s5.8-1.6 8-4"
        fill="none"
        stroke="currentColor"
        stroke-width="2.2"
        stroke-linecap="round"
      />
    </svg>
  );
}

export default function CooperativaBlock() {
  return (
    <section class="home-block coop-block" id="nuestra-cooperativa">
      <header class="home-block-head">
        <h2>Nuestra cooperativa</h2>
        <p class="muted coop-lead">{COOPERATIVA_INFO.descripcion}</p>
      </header>
      <div class="coop-grid">
        <article class="coop-pillar">
          <span class="coop-icon" aria-hidden="true">
            <IconMision />
          </span>
          <h3>Misión</h3>
          <p>{COOPERATIVA_INFO.mision}</p>
        </article>
        <article class="coop-pillar">
          <span class="coop-icon" aria-hidden="true">
            <IconVision />
          </span>
          <h3>Visión</h3>
          <p>{COOPERATIVA_INFO.vision}</p>
        </article>
        <article class="coop-pillar">
          <span class="coop-icon" aria-hidden="true">
            <IconValores />
          </span>
          <h3>Valores</h3>
          <ul class="valores-list">
            <For each={COOPERATIVA_INFO.valores}>{(v) => <li>{v}</li>}</For>
          </ul>
        </article>
      </div>
    </section>
  );
}
