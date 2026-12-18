import { createStore } from "solid-js/store";

const [uiState, setUiState] = createStore({
  vista: "home",
  payload: null,
  chatOpen: false,
  unread: 0,
});

export function setVista(vista, payload = null) {
  if (!vista) return;
  // Alias legacy
  const normalized = vista === "cuenta" ? "perfil" : vista;
  setUiState({
    vista: normalized,
    payload: payload ?? null,
  });
}

export function resetVista() {
  setUiState({ vista: "home", payload: null });
}

export function openChat() {
  setUiState({ chatOpen: true, unread: 0 });
}

export function closeChat() {
  setUiState({ chatOpen: false });
}

export function toggleChat() {
  if (uiState.chatOpen) {
    setUiState({ chatOpen: false });
  } else {
    setUiState({ chatOpen: true, unread: 0 });
  }
}

export function bumpUnread() {
  if (!uiState.chatOpen) {
    setUiState("unread", uiState.unread + 1);
  }
}

export { uiState, setUiState };
