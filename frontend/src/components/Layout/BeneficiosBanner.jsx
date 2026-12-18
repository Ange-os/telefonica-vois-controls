import { For, Show, createSignal } from "solid-js";
import { BENEFICIOS_BANNER } from "../../data/beneficios";

export default function BeneficiosBanner(props) {
  const [open, setOpen] = createSignal(!props.compact);

  function toggle() {
    if (!props.compact) return;
    setOpen((v) => !v);
  }

  return (
    <div class={`beneficios-banner ${props.compact ? "compact" : ""}`} classList={{ "is-open": open() }}>
      <Show
        when={props.compact}
        fallback={<p class="beneficios-title">Beneficios para socios</p>}
      >
        <button
          type="button"
          class="beneficios-title"
          aria-expanded={open()}
          onClick={toggle}
        >
          Beneficios para socios
          <span class="beneficios-chevron" aria-hidden="true">
            {open() ? "▴" : "▾"}
          </span>
        </button>
      </Show>
      <ul>
        <For each={BENEFICIOS_BANNER}>{(b) => <li>{b.texto}</li>}</For>
      </ul>
    </div>
  );
}
