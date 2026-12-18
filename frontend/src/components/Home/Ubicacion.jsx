import { UBICACION } from "../../data/siteContent";

function IconClock() {
  return (
    <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
      <circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.8" />
      <path d="M12 7v5.2l3.2 2" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
    </svg>
  );
}

function IconPin() {
  return (
    <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
      <path
        d="M12 21s7-6.2 7-11.2A7 7 0 0 0 5 9.8C5 14.8 12 21 12 21z"
        fill="none"
        stroke="currentColor"
        stroke-width="1.8"
      />
      <circle cx="12" cy="9.8" r="2.2" fill="currentColor" />
    </svg>
  );
}

function IconPhone() {
  return (
    <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
      <path
        d="M7 3.8h3.2l1 4.2-2 1.2a12 12 0 0 0 5.6 5.6l1.2-2 4.2 1V20a1.6 1.6 0 0 1-1.7 1.6A16.5 16.5 0 0 1 3.4 5.5 1.6 1.6 0 0 1 5 3.8H7z"
        fill="none"
        stroke="currentColor"
        stroke-width="1.8"
        stroke-linejoin="round"
      />
    </svg>
  );
}

function IconWhatsapp() {
  return (
    <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
      <path
        d="M12 3.2A8.3 8.3 0 0 0 5.1 16.2L4 20.5l4.4-1.1A8.3 8.3 0 1 0 12 3.2z"
        fill="none"
        stroke="currentColor"
        stroke-width="1.8"
      />
      <path d="M9.2 9.4c1.8 3.2 3.8 4.6 5.6 5.2" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
    </svg>
  );
}

function IconWeb() {
  return (
    <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true">
      <circle cx="12" cy="12" r="8.2" fill="none" stroke="currentColor" stroke-width="1.8" />
      <path d="M4 12h16M12 4c2.4 2.6 3.6 5.3 3.6 8S14.4 17.4 12 20c-2.4-2.6-3.6-5.3-3.6-8S9.6 6.6 12 4z" fill="none" stroke="currentColor" stroke-width="1.6" />
    </svg>
  );
}

function IconInstagram() {
  return (
    <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">
      <rect x="3.5" y="3.5" width="17" height="17" rx="5" fill="none" stroke="currentColor" stroke-width="1.8" />
      <circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="1.8" />
      <circle cx="17.2" cy="6.8" r="1.1" fill="currentColor" />
    </svg>
  );
}

function IconFacebook() {
  return (
    <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">
      <path
        d="M14 8.5h2.5V5.2H14c-2.6 0-4.3 1.8-4.3 4.5V12H7.2v3.3h2.5V21h3.4v-5.7h2.7l.6-3.3h-3.3V10c0-.9.3-1.5 1-1.5z"
        fill="currentColor"
      />
    </svg>
  );
}

function IconYoutube() {
  return (
    <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">
      <rect x="2.8" y="6.2" width="18.4" height="11.6" rx="3" fill="none" stroke="currentColor" stroke-width="1.8" />
      <path d="M10.4 9.4v5.2L15.4 12z" fill="currentColor" />
    </svg>
  );
}

export default function Ubicacion() {
  return (
    <section class="home-block ubicacion-block" id="donde-estamos">
      <div class="ubicacion-grid">
        <div class="ubicacion-info">
          <header class="home-block-head">
            <h2>Dónde estamos</h2>
            <p class="muted">{UBICACION.lead}</p>
          </header>

          <ul class="ubicacion-contactos">
            <li>
              <span class="ubi-icon">
                <IconClock />
              </span>
              <span>
                <strong>Horario de atención</strong>
                {UBICACION.horarios}
              </span>
            </li>
            <li>
              <span class="ubi-icon">
                <IconPin />
              </span>
              <span>
                <strong>Dirección</strong>
                {UBICACION.direccion}
              </span>
            </li>
            <li>
              <span class="ubi-icon">
                <IconPhone />
              </span>
              <span>
                <strong>Atención al Cliente</strong>
                {UBICACION.telefonos.atencion}
              </span>
            </li>
            <li>
              <span class="ubi-icon">
                <IconPhone />
              </span>
              <span>
                <strong>Cobranzas</strong>
                {UBICACION.telefonos.cobranzas}
              </span>
            </li>
            <li>
              <span class="ubi-icon">
                <IconPhone />
              </span>
              <span>
                <strong>Internet</strong>
                {UBICACION.telefonos.internet}
              </span>
            </li>
            <li>
              <span class="ubi-icon">
                <IconWhatsapp />
              </span>
              <span>
                <strong>WhatsApp</strong>
                {UBICACION.telefonos.whatsapp}
              </span>
            </li>
            <li>
              <span class="ubi-icon">
                <IconWeb />
              </span>
              <span>
                <strong>Autogestión</strong>
                <a href={UBICACION.portales.autogestion} target="_blank" rel="noopener noreferrer">
                  micoopmerlosl.com.ar
                </a>
              </span>
            </li>
          </ul>

          <div class="ubicacion-redes">
            <p>Seguinos en las redes</p>
            <ul>
              <li class="red-ig" title={UBICACION.redes.instagram} aria-label="Instagram">
                <IconInstagram />
              </li>
              <li class="red-fb" title={UBICACION.redes.facebook} aria-label="Facebook">
                <IconFacebook />
              </li>
              <li class="red-yt" title={UBICACION.redes.youtube} aria-label="YouTube">
                <IconYoutube />
              </li>
            </ul>
          </div>
        </div>

        <div class="ubicacion-map">
          <iframe
            title="Mapa de Cooperativa Telefónica Merlo"
            src={UBICACION.mapsEmbed}
            loading="lazy"
            referrerpolicy="no-referrer-when-downgrade"
            allowfullscreen
          />
          <a class="mapa-abrir" href={UBICACION.mapsLink} target="_blank" rel="noopener noreferrer">
            Abrir en Google Maps
          </a>
        </div>
      </div>
    </section>
  );
}
