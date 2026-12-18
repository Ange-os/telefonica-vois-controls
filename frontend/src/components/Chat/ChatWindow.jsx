import { For, Show, createEffect, createSignal, onMount } from "solid-js";
import {
  CHIPS_SERVICIOS,
  FORM_RECLAMO,
  TEMPLATES,
  chipsRoot,
  chipsTrasServicio,
  plantillaServicio,
} from "../../data/chatMenus";
import { borrarMemoriaChat, chatAgente, enviarVoz, listGuiaContactos, setToken } from "../../services/api";
import { getToken } from "../../services/auth";
import { addMessage, chatState, refreshWelcomeChips } from "../../store/chatStore";
import { userState } from "../../store/userStore";
import { BRAND_ASSETS } from "../../data/siteContent";
import { bumpUnread, closeChat, setVista, uiState } from "../../store/uiStore";
import { descargarBoletasPendientes } from "../../utils/boletas";
import { enfocar } from "../../utils/foco";
import { iniciarGrabacion, soportaVoz } from "../../utils/grabadora";
import { callar, desbloquearHabla, hablar, soportaHabla } from "../../utils/habla";
import { marcarAvisado, setEstadoVoz, setNivelVoz, toggleSilencio, vozState } from "../../store/vozStore";
import BeneficiosBanner from "../Layout/BeneficiosBanner";
import DynamicForm from "./DynamicForm";
import InputBox from "./InputBox";
import LoginForm from "./LoginForm";
import RegisterForm from "./RegisterForm";
import Message from "./Message";

export default function ChatWindow(props) {
  const [busy, setBusy] = createSignal(false);
  const [showLogin, setShowLogin] = createSignal(false);
  const [showRegister, setShowRegister] = createSignal(false);
  const [loginHint, setLoginHint] = createSignal("");
  const [registerHint, setRegisterHint] = createSignal("");
  const [dynForm, setDynForm] = createSignal(null);
  const [pendingAfterLogin, setPendingAfterLogin] = createSignal(null);
  let listRef;
  let sendRef = async (_input) => {};

  createEffect(() => {
    refreshWelcomeChips(!!props.isAuthenticated, !!props.isAdmin, userState.user?.rol || null);
  });

  createEffect(() => {
    chatState.messages.length;
    if (listRef) listRef.scrollTop = listRef.scrollHeight;
  });

  function menuChips(user) {
    const authed = !!props.isAuthenticated || !!getToken() || !!user;
    const rol = user?.rol || userState.user?.rol || (props.isAdmin ? "admin" : null);
    const admin = rol === "admin" || (!user && !!props.isAdmin);
    return chipsRoot(authed, admin, rol);
  }

  function agentReply(contenido, chips = null, extra = {}) {
    addMessage({
      role: "agent",
      tipo: "texto",
      contenido,
      chips: chips || undefined,
      ...extra,
    });
    bumpUnread();
  }

  function openLogin(hint, pending = null) {
    setPendingAfterLogin(pending);
    setLoginHint(hint || TEMPLATES.login);
    setShowLogin(true);
    setShowRegister(false);
    setDynForm(null);
    agentReply(hint || TEMPLATES.login);
  }

  function openRegister(hint) {
    setRegisterHint(hint || TEMPLATES.register);
    setShowRegister(true);
    setShowLogin(false);
    setDynForm(null);
    agentReply(hint || TEMPLATES.register);
  }

  function openReclamoForm() {
    setShowLogin(false);
    setShowRegister(false);
    setDynForm({
      contenido: TEMPLATES.reclamos,
      formulario: FORM_RECLAMO,
    });
    agentReply(TEMPLATES.reclamos, menuChips());
  }

  async function openGuia() {
    setBusy(true);
    try {
      const rows = await listGuiaContactos();
      const contactos = Array.isArray(rows) ? rows : rows?.contactos || rows?.comercios || [];
      setVista("guia_telefonica", { contactos });
      agentReply(TEMPLATES.guia, chipsTrasServicio());
    } catch (err) {
      agentReply(err.message || "No pude cargar la Guía Telefónica.", chipsTrasServicio());
    } finally {
      setBusy(false);
    }
  }
  async function openFacturas() {
    setVista("perfil");
    agentReply(TEMPLATES.facturas, menuChips());
    await props.onDataUpdate?.({ vista: "perfil", datos: {} });
  }

  async function openPerfil() {
    setVista("perfil");
    agentReply(TEMPLATES.perfil, menuChips());
    await props.onDataUpdate?.({ vista: "perfil", datos: {} });
  }

  function openAdmin(section) {
    const payload = {
      section: section || "admin-reclamos",
      expand: true,
      focusTick: Date.now(),
    };
    setVista("admin", payload);
    agentReply(TEMPLATES.admin, menuChips());
  }

  function openServicio(vista) {
    setVista(vista, null);
    agentReply(plantillaServicio(vista), chipsTrasServicio());
  }

  function showServiciosMenu() {
    agentReply(TEMPLATES.servicios, CHIPS_SERVICIOS);
  }

  function showRootMenu() {
    const chips = menuChips();
    agentReply(props.isAdmin ? TEMPLATES.menuAdmin : TEMPLATES.menu, chips);
  }

  /** Router de chips: sin LLM / sin /agente/chat */
  async function handleChip(chip, options = {}) {
    if (!chip?.action) return;
    const { silentUser } = options;
    if (!silentUser) {
      addMessage({ role: "user", tipo: "texto", contenido: chip.label || chip.action });
    }

    const authed = !!props.isAuthenticated || !!getToken();

    switch (chip.action) {
      case "menu":
        showRootMenu();
        return;
      case "servicios":
        showServiciosMenu();
        return;
      case "login":
        openLogin(TEMPLATES.login, null);
        return;
      case "register":
        openRegister(TEMPLATES.register);
        return;
      case "admin":
        if (!authed) {
          openLogin(TEMPLATES.login, "admin");
          return;
        }
        openAdmin(chip.section);
        return;
      case "facturas":
        if (!authed) {
          openLogin(TEMPLATES.loginForFacturas, "facturas");
          return;
        }
        if (props.isAdmin) {
          openAdmin();
          return;
        }
        await openFacturas();
        return;
      case "reclamos":
        if (!authed) {
          openLogin(TEMPLATES.loginForReclamos, "reclamos");
          return;
        }
        if (props.isAdmin) {
          openAdmin("admin-reclamos");
          return;
        }
        openReclamoForm();
        return;
      case "perfil":
        if (!authed) {
          openLogin(TEMPLATES.login, "perfil");
          return;
        }
        if (props.isAdmin) {
          openAdmin();
          return;
        }
        await openPerfil();
        return;
      case "guia":
        await openGuia();
        return;
      case "servicio":
        openServicio(chip.vista || chip.servicioId);
        return;
      default:
        agentReply("Opción no reconocida. Volvé al menú.", menuChips());
    }
  }

  async function handleAgentResponse(data) {
    if (data.token) {
      setToken(data.token);
      await props.onAuthenticated?.(data);
    }

    if (data.vista) {
      const payload = { ...(data.datos || {}) };
      if (payload.section) {
        payload.expand = payload.expand !== false;
        payload.focusTick = Date.now();
      }
      setVista(data.vista, Object.keys(payload).length ? payload : null);
      if (payload.foco) {
        enfocar(payload.foco);
        // En pantallas angostas el chat tapa el contenido: se minimiza para que se vea lo señalado
        if (window.matchMedia?.("(max-width: 960px)").matches) setTimeout(closeChat, 600);
      }
    }

    const formName = data.formulario?.nombre;
    if (data.tipo === "formulario" && formName === "login") {
      setShowLogin(true);
      setShowRegister(false);
      setLoginHint(data.contenido || "");
      setDynForm(null);
    } else if (data.tipo === "formulario" && formName === "registro") {
      setShowRegister(true);
      setShowLogin(false);
      setRegisterHint(data.contenido || TEMPLATES.register);
      setDynForm(null);
    } else if (data.tipo === "formulario" && data.formulario) {
      setShowLogin(false);
      setShowRegister(false);
      setDynForm({ contenido: data.contenido, formulario: data.formulario });
    } else {
      setDynForm(null);
    }

    const chips =
      data.chips ||
      (data.tipo === "formulario" ? undefined : menuChips(data.datos?.user));

    addMessage({
      role: "agent",
      tipo: data.tipo,
      contenido: data.contenido,
      datos: data.datos,
      formulario: data.formulario,
      vista: data.vista,
      accion: data.accion,
      chips,
    });
    bumpUnread();

    if (
      data.datos?.user ||
      data.datos?.saldo ||
      data.datos?.facturas ||
      data.vista === "cuenta" ||
      data.vista === "perfil" ||
      data.vista === "admin"
    ) {
      await props.onDataUpdate?.(data);
    }

    const accion = data.accion;
    if (accion?.tipo === "descargar_boletas") {
      const ids = accion.factura_ids || data.datos?.boleta_ids || [];
      const meta = {};
      for (const f of data.datos?.facturas || []) {
        if (ids.includes(f.id) || ids.includes(Number(f.id))) {
          meta[f.id] = { periodo: f.periodo };
        }
      }
      try {
        await descargarBoletasPendientes(ids, meta);
      } catch (err) {
        agentReply(err.message || "No pude descargar las boletas.", menuChips());
      }
    }
  }

  /** Texto libre → agente (LLM o fallback). Objetos chip → router local. */
  async function sendInput(input, options = {}) {
    if (input && typeof input === "object" && input.action) {
      return handleChip(input, options);
    }
    return sendText(String(input || ""), options);
  }

  async function sendText(text, options = {}) {
    const { silentUser, canal, duracionAudioMs } = options;
    if (!silentUser) {
      let label = text;
      if (text.startsWith("__PAGO__")) label = "Quiero pagar una factura";
      else if (text.startsWith("__RECLAMO__")) label = "Envié un reclamo";
      else if (text.startsWith("__LOGIN__")) label = "Iniciar sesión";
      else if (text.startsWith("__REGISTER__")) label = "Crear usuario";
      addMessage({ role: "user", tipo: "texto", contenido: label });
    }
    setBusy(true);
    try {
      const vista = uiState.vista && uiState.vista !== "home" ? uiState.vista : undefined;
      const extra = canal === "voz" ? { canal: "voz", duracion_audio_ms: duracionAudioMs || 0 } : {};
      const data = await chatAgente(text, getToken(), vista, extra);
      await handleAgentResponse(data);
      if (canal === "voz" && !vozState.silenciado && data.contenido) {
        // Solo responde en voz alta si le hablaron
        setEstadoVoz("hablando");
        await hablar(data.contenido);
      }
    } catch (err) {
      addMessage({
        role: "agent",
        tipo: "texto",
        contenido: err.message || "Error al contactar al agente",
        chips: menuChips(),
      });
      bumpUnread();
    } finally {
      setBusy(false);
      if (vozState.estado === "hablando") setEstadoVoz("inactivo");
    }
  }

  // --- Voz: tocar para hablar. El audio se transcribe y se descarta; no se guarda. ---
  let grabacion = null;
  const micSoportado = soportaVoz();

  async function toggleMic() {
    if (vozState.estado === "escuchando") {
      grabacion?.detener();
      return;
    }
    if (vozState.estado === "pensando") return;
    callar(); // tocar el micrófono interrumpe al asistente
    desbloquearHabla();
    if (!vozState.avisado) {
      marcarAvisado();
      agentReply(
        "Tu voz se convierte en texto y el audio no se guarda en este sitio. Por seguridad, las contraseñas escribilas en el formulario."
      );
    }
    try {
      setEstadoVoz("escuchando");
      grabacion = await iniciarGrabacion({ onNivel: setNivelVoz });
      const res = await grabacion.resultado;
      grabacion = null;
      if (!res) {
        setEstadoVoz("inactivo");
        return;
      }
      setEstadoVoz("pensando");
      const { texto, duracion_ms } = await enviarVoz(res.wav);
      setEstadoVoz("inactivo");
      await sendText(texto, { canal: "voz", duracionAudioMs: duracion_ms });
    } catch (err) {
      grabacion = null;
      setEstadoVoz("inactivo");
      const negado = err?.name === "NotAllowedError" || err?.name === "SecurityError";
      agentReply(
        negado
          ? "No tengo permiso para usar el micrófono. Habilitalo en el navegador o escribime tu consulta."
          : err?.name === "NotFoundError"
            ? "No encuentro un micrófono en este dispositivo. Escribime tu consulta."
            : err.message || "No pude usar la voz. Escribime tu consulta.",
        menuChips()
      );
    }
  }

  function cancelarMic() {
    grabacion?.cancelar();
  }

  function onSilencio() {
    if (toggleSilencio()) callar();
  }

  async function borrarMemoria() {
    try {
      await borrarMemoriaChat();
      agentReply("Listo, borré lo que recordaba de nuestras conversaciones.", menuChips());
    } catch (err) {
      agentReply(err.message || "No pude borrar la conversación.", menuChips());
    }
  }

  sendRef = sendInput;

  onMount(() => {
    props.registerSend?.((input, opts) => sendRef(input, opts));
  });

  async function submitLogin({ nro_socio, password }) {
    setBusy(true);
    try {
      const payload = JSON.stringify({ nro_socio, password });
      const data = await chatAgente(`__LOGIN__${payload}`, getToken(), uiState.vista);
      addMessage({
        role: "user",
        tipo: "texto",
        contenido: `Iniciar sesión como ${nro_socio}`,
      });
      if (!data.token) {
        setShowLogin(true);
        addMessage({
          role: "agent",
          tipo: "texto",
          contenido: data.contenido || "Login fallido. Revisá socio y contraseña.",
        });
        bumpUnread();
        throw new Error(data.contenido || "Login fallido");
      }
      setShowLogin(false);
      setShowRegister(false);
      await handleAgentResponse(data);

      const pending = pendingAfterLogin();
      setPendingAfterLogin(null);
      const admin = data.datos?.user?.rol === "admin";
      if (admin) {
        const section =
          pending === "reclamos"
            ? "admin-reclamos"
            : pending === "admin"
              ? "admin-reclamos"
              : null;
        if (section) {
          requestAnimationFrame(() => {
            document.getElementById(section)?.scrollIntoView({ behavior: "smooth", block: "start" });
          });
        }
        return;
      }
      if (pending === "facturas") await openFacturas();
      else if (pending === "reclamos") openReclamoForm();
      else if (pending === "perfil") await openPerfil();
    } finally {
      setBusy(false);
    }
  }

  async function submitRegister(values) {
    setBusy(true);
    try {
      const data = await chatAgente(`__REGISTER__${JSON.stringify(values)}`, getToken(), uiState.vista);
      addMessage({
        role: "user",
        tipo: "texto",
        contenido: `Crear usuario ${values.username}`,
      });
      if (!data.token) {
        setShowRegister(true);
        addMessage({
          role: "agent",
          tipo: "texto",
          contenido: data.contenido || "No se pudo crear el usuario.",
        });
        bumpUnread();
        throw new Error(data.contenido || "No se pudo crear el usuario");
      }
      setShowRegister(false);
      setShowLogin(false);
      await handleAgentResponse(data);
    } finally {
      setBusy(false);
    }
  }

  async function submitDynForm(values) {
    const nombre = dynForm()?.formulario?.nombre;
    setDynForm(null);
    if (nombre === "reclamo") {
      addMessage({ role: "user", tipo: "texto", contenido: "Envié un reclamo" });
      await sendText(`__RECLAMO__${JSON.stringify(values)}`, { silentUser: true });
    }
  }

  return (
    <section class="chat-window sticky-chat">
      <header class="chat-header">
        <div class="chat-header-brand">
          <img class="chat-avatar" src={BRAND_ASSETS.bot} alt="" width="36" height="36" />
          <h1>Asistente</h1>
        </div>
        <div class="header-meta">
          <Show when={soportaHabla() && micSoportado}>
            <button
              type="button"
              class="header-icon-btn"
              aria-pressed={vozState.silenciado}
              aria-label={vozState.silenciado ? "Activar respuestas en voz" : "Silenciar respuestas en voz"}
              title={vozState.silenciado ? "Activar respuestas en voz" : "Silenciar respuestas en voz"}
              onClick={onSilencio}
            >
              {vozState.silenciado ? "🔇" : "🔊"}
            </button>
          </Show>
          <Show when={props.isAuthenticated}>
            <button type="button" class="header-icon-btn" title="Borrar lo que recuerda el asistente" onClick={borrarMemoria}>
              🗑
            </button>
          </Show>
          <Show when={props.isAuthenticated}>
            <span class="badge-online">
              {props.isAdmin ? "Admin" : userState.user?.rol === "user" ? "Usuario" : "Sesión"}
            </span>
          </Show>
        </div>
      </header>

      <div class="chat-beneficios">
        <BeneficiosBanner compact />
      </div>

      <div class="chat-messages" ref={listRef}>
        <For each={chatState.messages}>
          {(m) => (
            <Message
              message={m}
              disabled={busy()}
              onChip={(chip) => handleChip(chip)}
              onAccion={async (accion) => {
                if (accion?.url) {
                  window.open(accion.url, "_blank", "noopener,noreferrer");
                  return;
                }
                if (accion?.tipo === "descargar_boletas") {
                  try {
                    await descargarBoletasPendientes(accion.factura_ids || []);
                  } catch (err) {
                    agentReply(err.message || "No pude descargar las boletas.", menuChips());
                  }
                }
              }}
            />
          )}
        </For>
        <Show when={showLogin()}>
          <LoginForm
            contenido={loginHint()}
            onSubmit={submitLogin}
            onSwitchRegister={() => openRegister(TEMPLATES.register)}
          />
        </Show>
        <Show when={showRegister()}>
          <RegisterForm
            contenido={registerHint()}
            onSubmit={submitRegister}
            onSwitchLogin={() => openLogin(TEMPLATES.login, null)}
          />
        </Show>
        <Show when={dynForm()} keyed>
          {(df) => (
            <DynamicForm contenido={df.contenido} formulario={df.formulario} onSubmit={submitDynForm} />
          )}
        </Show>
      </div>

      <InputBox onSend={sendText} disabled={busy()} micSoportado={micSoportado} onMic={toggleMic} onCancelMic={cancelarMic} />
    </section>
  );
}
