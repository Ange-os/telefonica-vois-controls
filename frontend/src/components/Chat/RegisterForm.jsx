import { Show, createSignal } from "solid-js";
import PasswordInput from "./PasswordInput";
import RecaptchaAnchor from "./RecaptchaAnchor";

export default function RegisterForm(props) {
  const [nroCuenta, setNroCuenta] = createSignal("");
  const [dni, setDni] = createSignal("");
  const [email, setEmail] = createSignal("");
  const [username, setUsername] = createSignal("");
  const [password, setPassword] = createSignal("");
  const [captcha, setCaptcha] = createSignal(false);
  const [helpOpen, setHelpOpen] = createSignal(false);
  const [error, setError] = createSignal("");
  const [loading, setLoading] = createSignal(false);

  async function submit(e) {
    e.preventDefault();
    setError("");
    if (!captcha()) {
      setError("Confirmá que no sos un robot");
      return;
    }
    setLoading(true);
    try {
      await props.onSubmit({
        nro_cuenta: nroCuenta().trim(),
        dni_titular: dni().trim(),
        email: email().trim(),
        username: username().trim(),
        password: password(),
        recaptcha_ok: true,
      });
    } catch (err) {
      setError(err.message || "No se pudo crear el usuario");
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <form class="login-form register-form" onSubmit={submit}>
        <p class="login-form-title">{props.contenido || "Creá tu usuario"}</p>
        <label>
          <span class="field-label-row">
            Nro. de cuenta
            <button
              type="button"
              class="text-btn"
              onClick={() => setHelpOpen(true)}
            >
              Ver ubicación en la factura
            </button>
          </span>
          <input
            type="text"
            inputmode="numeric"
            value={nroCuenta()}
            onInput={(e) => setNroCuenta(e.currentTarget.value)}
            required
            autocomplete="off"
          />
        </label>
        <label>
          DNI del titular
          <input
            type="text"
            inputmode="numeric"
            value={dni()}
            onInput={(e) => setDni(e.currentTarget.value)}
            required
            autocomplete="off"
          />
        </label>
        <label>
          Correo electrónico
          <input
            type="email"
            value={email()}
            onInput={(e) => setEmail(e.currentTarget.value)}
            required
            autocomplete="email"
          />
        </label>
        <label>
          Nombre de usuario
          <input
            type="text"
            value={username()}
            onInput={(e) => setUsername(e.currentTarget.value)}
            required
            minlength="3"
            maxlength="40"
            autocomplete="username"
          />
        </label>
        <label>
          Contraseña
          <PasswordInput
            value={password()}
            onInput={(e) => setPassword(e.currentTarget.value)}
            required
            autocomplete="new-password"
          />
        </label>
        <RecaptchaAnchor checked={captcha()} onChange={setCaptcha} required />
        {error() && <p class="form-error">{error()}</p>}
        <button type="submit" disabled={loading()}>
          {loading() ? "Creando…" : "Crear usuario"}
        </button>
        <Show when={props.onSwitchLogin}>
          <button type="button" class="text-btn text-btn-center" onClick={() => props.onSwitchLogin()}>
            Ya tengo usuario — Ingresar
          </button>
        </Show>
      </form>

      <Show when={helpOpen()}>
        <div
          class="help-modal-overlay"
          role="presentation"
          onClick={() => setHelpOpen(false)}
        >
          <div
            class="help-modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="help-cuenta-title"
            onClick={(e) => e.stopPropagation()}
          >
            <h3 id="help-cuenta-title">Número de cuenta en la factura</h3>
            <p>
              En la factura, buscá el recuadro <strong>DATOS DEL ABONADO</strong>.
              El <strong>Nº de cuenta</strong> está al lado de Abonado Nº (casillero resaltado).
            </p>
            <img
              class="help-modal-img"
              src="/assets/ayuda-nro-cuenta.jpeg"
              alt="Encabezado de la factura: DATOS DEL ABONADO, con el Nº de cuenta resaltado"
            />
            <button type="button" class="nav-btn" onClick={() => setHelpOpen(false)}>
              Cerrar
            </button>
          </div>
        </div>
      </Show>
    </>
  );
}
