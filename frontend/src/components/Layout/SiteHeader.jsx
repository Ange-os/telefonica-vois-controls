import { Show } from "solid-js";
import { BRAND_ASSETS } from "../../data/siteContent";

export default function SiteHeader(props) {
  return (
    <header class="site-header">
      <button
        type="button"
        class="site-brand"
        onClick={() => props.onGoHome?.()}
        aria-label="Cooperativa Telefónica Merlo — Inicio"
      >
        <img
          class="brand-logo"
          src={BRAND_ASSETS.logo}
          alt="Cooperativa Telefónica Merlo"
          height="56"
        />
      </button>
      <nav class="site-nav" aria-label="Principal">
        <button type="button" class="nav-btn" onClick={() => props.onGoHome?.()}>
          Inicio
        </button>
        <Show when={props.isAuthenticated}>
          <button type="button" class="nav-btn" onClick={() => props.onGoPerfil?.()}>
            {props.isAdmin ? "Admin" : "Mi perfil"}
          </button>
          <button type="button" class="nav-btn nav-logout" onClick={() => props.onLogout?.()}>
            Salir
          </button>
        </Show>
        <Show when={!props.isAuthenticated}>
          <button type="button" class="nav-btn" onClick={() => props.onAskRegister?.()}>
            Crear usuario
          </button>
          <button type="button" class="nav-btn nav-cta" onClick={() => props.onAskLogin?.()}>
            Ingresar
          </button>
        </Show>
      </nav>
    </header>
  );
}
