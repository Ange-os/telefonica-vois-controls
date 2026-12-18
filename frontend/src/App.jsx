import { Show, createSignal, onMount } from "solid-js";
import ChatDock from "./components/Chat/ChatDock";
import ContentArea from "./components/Dashboard/ContentArea";
import SiteHeader from "./components/Layout/SiteHeader";
import { SERVICIOS_COOP } from "./data/siteContent";
import { clearAuth, getFacturas, getMe, getSaldo, getToken } from "./services/api";
import { setUserState, userState } from "./store/userStore";
import { resetChat } from "./store/chatStore";
import { callar } from "./utils/habla";
import { openChat, resetVista, setVista, uiState } from "./store/uiStore";

export default function App() {
  const [isAuthenticated, setIsAuthenticated] = createSignal(false);
  const [isAdmin, setIsAdmin] = createSignal(false);
  const [loading, setLoading] = createSignal(true);
  let sendToChat = null;

  async function loadDashboard() {
    const [me, saldo, facturas] = await Promise.all([getMe(), getSaldo(), getFacturas()]);
    setUserState({ user: me, saldo, facturas });
    setIsAuthenticated(true);
    setIsAdmin((me.rol || "socio") === "admin");
  }

  onMount(async () => {
    const token = getToken();
    if (!token) {
      setLoading(false);
      return;
    }
    try {
      await loadDashboard();
    } catch {
      clearAuth();
      setIsAuthenticated(false);
      setIsAdmin(false);
      setUserState({ user: null, saldo: null, facturas: [] });
    } finally {
      setLoading(false);
    }
  });

  async function onAuthenticated(data) {
    await loadDashboard();
    const rol = data?.datos?.user?.rol || userState.user?.rol;
    if (rol === "admin") setVista("admin");
    else setVista("perfil");
  }

  async function onDataUpdate(data) {
    if (data.datos?.user) {
      setUserState("user", data.datos.user);
      setIsAuthenticated(true);
      setIsAdmin((data.datos.user.rol || "socio") === "admin");
    }
    if (!getToken()) return;
    try {
      if (data.datos?.saldo) setUserState("saldo", data.datos.saldo);
      if (data.datos?.facturas) setUserState("facturas", data.datos.facturas);
      if (!userState.user) {
        const me = await getMe();
        setUserState("user", me);
        setIsAdmin((me.rol || "socio") === "admin");
      }
      if (
        (data.vista === "cuenta" || data.vista === "perfil") &&
        (!data.datos?.saldo || !data.datos?.facturas)
      ) {
        const [saldo, facturas] = await Promise.all([getSaldo(), getFacturas()]);
        setUserState({ saldo, facturas });
      }
      setIsAuthenticated(true);
    } catch {
      /* ignore */
    }
  }

  function logout() {
    clearAuth();
    setIsAuthenticated(false);
    setIsAdmin(false);
    setUserState({ user: null, saldo: null, facturas: [] });
    callar();
    resetChat();
    resetVista();
  }

  /** UX → solo cambia vista, sin mensaje en el chat */
  function onSelectServicio(servicio) {
    const item =
      typeof servicio === "string"
        ? SERVICIOS_COOP.find((s) => s.id === servicio || s.vista === servicio)
        : servicio;
    const vista = item?.vista || item?.id || (typeof servicio === "string" ? servicio : "home");
    setVista(vista, null);
  }

  function goHome() {
    setVista("home");
  }

  function onOpenNota(novedad) {
    if (!novedad?.id) return;
    setVista("novedad", novedad);
  }

  function onBackNovedades() {
    setVista("home");
    requestAnimationFrame(() => {
      document.getElementById("novedades")?.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }

  async function goPerfil() {
    if (!isAuthenticated()) {
      openChat();
      sendToChat?.({ action: "login", label: "Entrar" });
      return;
    }
    if (isAdmin()) {
      setVista("admin");
      return;
    }
    setVista("perfil");
    try {
      await loadDashboard();
    } catch {
      /* ignore */
    }
  }

  function onPedirPago(facturaId) {
    openChat();
    sendToChat?.(`__PAGO__${JSON.stringify({ factura_id: facturaId })}`);
  }

  return (
    <div class="app-shell">
      <div class="atmosphere" aria-hidden="true" />
      <div class="page-frame">
        <SiteHeader
          isAuthenticated={isAuthenticated()}
          isAdmin={isAdmin()}
          onGoHome={goHome}
          onGoPerfil={goPerfil}
          onLogout={logout}
          onAskLogin={() => {
            openChat();
            sendToChat?.({ action: "login", label: "Entrar" });
          }}
          onAskRegister={() => {
            openChat();
            sendToChat?.({ action: "register", label: "Registrarme" });
          }}
        />
        <main class={`layout-grid ${uiState.chatOpen ? "chat-open" : "chat-closed"}`}>
          <div class="main-column">
            <Show when={!loading()}>
              <ContentArea
                onSelectServicio={onSelectServicio}
                onPedirPago={onPedirPago}
                onOpenChat={() => openChat()}
                onOpenNota={onOpenNota}
                onBackNovedades={onBackNovedades}
              />
            </Show>
          </div>

          <ChatDock
            isAuthenticated={isAuthenticated()}
            isAdmin={isAdmin()}
            onAuthenticated={onAuthenticated}
            onDataUpdate={onDataUpdate}
            registerSend={(fn) => {
              sendToChat = fn;
            }}
          />
        </main>
      </div>
    </div>
  );
}
