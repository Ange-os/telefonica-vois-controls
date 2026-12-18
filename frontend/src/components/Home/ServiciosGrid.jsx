import { For, createSignal } from "solid-js";
import { BRAND_ASSETS, SERVICIOS_COOP, servicioByKey } from "../../data/siteContent";

export default function ServiciosGrid(props) {
  const [hoverId, setHoverId] = createSignal("");
  const [frontSrc, setFrontSrc] = createSignal("");
  const [backSrc, setBackSrc] = createSignal("");
  const [frontOn, setFrontOn] = createSignal(false);

  function showService(src) {
    if (!src) {
      setFrontOn(false);
      return;
    }
    if (frontOn()) {
      setBackSrc(src);
      setFrontOn(false);
    } else {
      setFrontSrc(src);
      setFrontOn(true);
    }
  }

  function onCardEnter(id) {
    setHoverId(id);
    showService(servicioByKey(id)?.image || "");
  }

  function onSectionLeave() {
    setHoverId("");
    showService("");
  }

  return (
    <section
      class="home-block servicios-block has-hero"
      id="nuestros-servicios"
      onMouseLeave={onSectionLeave}
    >
      <div
        class="servicios-hero-bg is-on is-default"
        style={{ "background-image": `url("${BRAND_ASSETS.serviciosDefault}")` }}
        aria-hidden="true"
      />
      <div
        class="servicios-hero-bg"
        classList={{ "is-on": !!hoverId() && !frontOn() }}
        style={{ "background-image": backSrc() ? `url("${backSrc()}")` : "none" }}
        aria-hidden="true"
      />
      <div
        class="servicios-hero-bg"
        classList={{ "is-on": !!hoverId() && frontOn() }}
        style={{ "background-image": frontSrc() ? `url("${frontSrc()}")` : "none" }}
        aria-hidden="true"
      />
      <header class="home-block-head">
        <h2>Nuestros servicios</h2>
        <p class="muted">Elegí un servicio o pedilo por el chat: el contenido se actualiza al instante.</p>
      </header>
      <ul class="servicios-coop-grid">
        <For each={SERVICIOS_COOP}>
          {(s) => (
            <li>
              <button
                type="button"
                class="servicio-coop-card"
                data-servicio={s.id}
                onClick={() => props.onSelect?.(s)}
                onMouseEnter={() => onCardEnter(s.id)}
                onFocus={() => onCardEnter(s.id)}
              >
                <strong>{s.label}</strong>
                <span>{s.blurb}</span>
              </button>
            </li>
          )}
        </For>
      </ul>
    </section>
  );
}
