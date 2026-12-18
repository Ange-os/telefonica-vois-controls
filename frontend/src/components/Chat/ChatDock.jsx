import { Show, createSignal, onCleanup, onMount } from "solid-js";
import { BRAND_ASSETS } from "../../data/siteContent";
import { vozState } from "../../store/vozStore";
import { closeChat, openChat, setUiState, uiState } from "../../store/uiStore";
import ChatWindow from "./ChatWindow";

export default function ChatDock(props) {
  const [wiggling, setWiggling] = createSignal(false);

  function onBotClick() {
    if (uiState.chatOpen) closeChat();
    else openChat();
  }

  onMount(() => {
    if (uiState.chatOpen) return;
    let done;
    const wait = setTimeout(() => {
      setWiggling(true);
      done = setTimeout(() => {
        setWiggling(false);
        if (!uiState.chatOpen && uiState.unread < 1) {
          setUiState("unread", 1);
        }
      }, 1600);
    }, 2000);
    onCleanup(() => {
      clearTimeout(wait);
      if (done) clearTimeout(done);
    });
  });

  return (
    <aside
      class={`chat-dock ${uiState.chatOpen ? "is-open" : "is-closed"}`}
      classList={{ "is-wiggle": wiggling() && !uiState.chatOpen }}
      aria-label="Asistente virtual"
    >
      <Show when={uiState.chatOpen}>
        <div
          class="chat-backdrop"
          aria-hidden="true"
          onClick={() => closeChat()}
        />
      </Show>

      <div class="chat-panel" classList={{ "is-visible": uiState.chatOpen }} aria-hidden={!uiState.chatOpen}>
        <ChatWindow
          isAuthenticated={props.isAuthenticated}
          isAdmin={props.isAdmin}
          onAuthenticated={props.onAuthenticated}
          onDataUpdate={props.onDataUpdate}
          registerSend={props.registerSend}
        />
      </div>

      <button
        type="button"
        class={`chat-bot-toggle ${uiState.chatOpen ? "is-sticker" : "is-fab"} voz-${vozState.estado}`}
        aria-label={uiState.chatOpen ? "Minimizar asistente" : "Abrir asistente"}
        onClick={onBotClick}
      >
        <img class="chat-bot-img" src={BRAND_ASSETS.bot} alt="" width="56" height="56" />
        <Show when={!uiState.chatOpen}>
          <span class="chat-invite-bubble" aria-hidden="true">
            <svg viewBox="0 0 24 24" width="20" height="20">
              <path
                fill="currentColor"
                d="M4 4h16a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H9l-5 4v-4H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z"
              />
            </svg>
          </span>
          <Show when={uiState.unread > 0}>
            <span class="fab-badge">{uiState.unread > 9 ? "9+" : uiState.unread}</span>
          </Show>
        </Show>
      </button>
    </aside>
  );
}
