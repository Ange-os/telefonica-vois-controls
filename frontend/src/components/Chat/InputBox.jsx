import { Show, createSignal } from "solid-js";
import { vozState } from "../../store/vozStore";

export default function InputBox(props) {
  const [text, setText] = createSignal("");

  function submit(e) {
    e.preventDefault();
    const value = text().trim();
    if (!value || props.disabled) return;
    props.onSend(value);
    setText("");
  }

  const escuchando = () => vozState.estado === "escuchando";
  const pensando = () => vozState.estado === "pensando";
  const etiqueta = () => {
    if (escuchando()) return "Escuchando… tocá para enviar";
    if (pensando()) return "Procesando tu voz…";
    if (vozState.estado === "hablando") return "Tocá para interrumpir y hablar";
    return "Hablar con el asistente";
  };

  return (
    <form class="chat-input" onSubmit={submit}>
      <Show when={props.micSoportado}>
        <button
          type="button"
          class="mic-btn"
          classList={{ "is-listening": escuchando(), "is-busy": pensando() }}
          style={{ "--nivel": vozState.nivel }}
          aria-label={etiqueta()}
          aria-pressed={escuchando()}
          title={etiqueta()}
          disabled={pensando() || (props.disabled && !escuchando())}
          onClick={() => props.onMic?.()}
        >
          <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
            <path
              fill="currentColor"
              d="M12 15a3 3 0 0 0 3-3V6a3 3 0 0 0-6 0v6a3 3 0 0 0 3 3Zm5-3a5 5 0 0 1-10 0H5a7 7 0 0 0 6 6.92V22h2v-3.08A7 7 0 0 0 19 12h-2Z"
            />
          </svg>
        </button>
        <Show when={escuchando()}>
          <button type="button" class="mic-cancel" aria-label="Cancelar grabación" onClick={() => props.onCancelMic?.()}>
            ✕
          </button>
        </Show>
      </Show>
      <input
        type="text"
        placeholder={escuchando() ? "Te escucho…" : "Escribí o tocá el micrófono…"}
        value={text()}
        onInput={(e) => setText(e.currentTarget.value)}
        disabled={props.disabled || escuchando()}
        autocomplete="off"
      />
      <button type="submit" disabled={props.disabled || !text().trim()}>
        Enviar
      </button>
      <span class="sr-only" role="status" aria-live="polite">
        {escuchando() ? "Escuchando" : pensando() ? "Procesando" : ""}
      </span>
    </form>
  );
}
