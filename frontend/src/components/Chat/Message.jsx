import { For, Show } from "solid-js";

export default function Message(props) {
  const isUser = () => props.message.role === "user";

  return (
    <div class={`msg ${isUser() ? "msg-user" : "msg-agent"}`}>
      <div class="msg-bubble">
        <p>{props.message.contenido}</p>
        <Show when={props.message.chips?.length}>
          <div class="msg-chips">
            <For each={props.message.chips}>
              {(c) => (
                <button
                  type="button"
                  class={`chip ${c.cta ? "chip-cta" : ""}`}
                  disabled={props.disabled}
                  onClick={() => props.onChip?.(c)}
                >
                  {c.label}
                </button>
              )}
            </For>
          </div>
        </Show>
        <Show when={props.message.accion?.url || props.message.accion?.tipo === "descargar_boletas"}>
          <button
            type="button"
            class="btn-whatsapp"
            disabled={props.disabled}
            onClick={() => props.onAccion?.(props.message.accion)}
          >
            {props.message.accion.label || "Abrir"}
          </button>
        </Show>
        {props.message.datos?.saldo && (
          <div class="msg-meta">
            Saldo: $
            {Number(props.message.datos.saldo.saldo ?? props.message.datos.saldo).toFixed(2)}
          </div>
        )}
      </div>
    </div>
  );
}
