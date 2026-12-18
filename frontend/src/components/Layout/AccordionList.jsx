import { For, Show, createEffect, createSignal } from "solid-js";

export function FoldBlock(props) {
  const [open, setOpen] = createSignal(props.defaultOpen === true);

  createEffect(() => {
    // forceOpen + openKey permiten reabrir aunque la sección sea la misma
    if (props.forceOpen) setOpen(true);
    void props.openKey;
  });

  return (
    <div
      id={props.id}
      class={`fold-block ${props.className || ""}`}
      classList={{ "is-open": open() }}
    >
      <button
        type="button"
        class="fold-title"
        aria-expanded={open()}
        onClick={() => setOpen((v) => !v)}
      >
        {props.title}
        <span class="beneficios-chevron" aria-hidden="true">
          {open() ? "▴" : "▾"}
        </span>
      </button>
      <div class="fold-body">{props.children}</div>
    </div>
  );
}

export default function AccordionList(props) {
  return (
    <FoldBlock
      id={props.id}
      title={props.title}
      defaultOpen={props.defaultOpen}
      forceOpen={props.forceOpen}
      openKey={props.openKey}
      className={props.blockClass}
    >
      <Show when={(props.items || []).length} fallback={<p class="muted">{props.empty || "Sin datos."}</p>}>
        <ul class={props.className || "admin-list"}>
          <For each={props.items}>{(item) => props.render(item)}</For>
        </ul>
      </Show>
    </FoldBlock>
  );
}
