import { createStore } from "solid-js/store";
import { TEMPLATES, chipsRoot } from "../data/chatMenus";

const [chatState, setChatState] = createStore({
  messages: [
    {
      id: "welcome",
      role: "agent",
      tipo: "texto",
      contenido: TEMPLATES.welcome,
      chips: chipsRoot(false),
    },
  ],
});

let msgCounter = 1;

export function addMessage(msg) {
  const id = `m-${msgCounter++}`;
  setChatState("messages", (prev) => [...prev, { id, ...msg }]);
  return id;
}

/** Deja solo el mensaje de bienvenida (al cerrar sesión en equipos compartidos). */
export function resetChat() {
  setChatState("messages", (prev) => (prev.length && prev[0].id === "welcome" ? [prev[0]] : prev));
}

/** Actualiza chips del welcome según sesión y rol (sin borrar el historial). */
export function refreshWelcomeChips(isAuthenticated, isAdmin = false, rol = null) {
  setChatState("messages", (prev) => {
    if (!prev.length || prev[0].id !== "welcome") return prev;
    const [first, ...rest] = prev;
    let contenido = TEMPLATES.welcome;
    if (isAdmin || rol === "admin") contenido = TEMPLATES.welcomeAdmin;
    else if (rol === "user") contenido = TEMPLATES.welcomeUser;
    else if (isAuthenticated) contenido = TEMPLATES.welcomeAuth;
    return [
      {
        ...first,
        contenido,
        chips: chipsRoot(!!isAuthenticated, !!isAdmin, rol),
      },
      ...rest,
    ];
  });
}

export { chatState, setChatState };
