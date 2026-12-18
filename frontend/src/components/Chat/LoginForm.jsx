import { Show, createSignal } from "solid-js";
import PasswordInput from "./PasswordInput";

export default function LoginForm(props) {
  const [nro, setNro] = createSignal("");
  const [password, setPassword] = createSignal("");
  const [error, setError] = createSignal("");
  const [loading, setLoading] = createSignal(false);

  async function submit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await props.onSubmit({ nro_socio: nro().trim(), password: password() });
      setNro("");
      setPassword("");
    } catch (err) {
      setError(err.message || "No se pudo iniciar sesión");
    } finally {
      setLoading(false);
    }
  }

  return (
    <form class="login-form" onSubmit={submit}>
      <p class="login-form-title">{props.contenido || "Iniciá sesión"}</p>
      <label>
        Usuario o nro. de socio
        <input
          type="text"
          value={nro()}
          onInput={(e) => setNro(e.currentTarget.value)}
          required
          autocomplete="username"
        />
      </label>
      <label>
        Contraseña
        <PasswordInput
          value={password()}
          onInput={(e) => setPassword(e.currentTarget.value)}
          required
          autocomplete="current-password"
        />
      </label>
      {error() && <p class="form-error">{error()}</p>}
      <button type="submit" disabled={loading()}>
        {loading() ? "Ingresando…" : "Ingresar"}
      </button>
      <Show when={props.onSwitchRegister}>
        <button type="button" class="text-btn text-btn-center" onClick={() => props.onSwitchRegister()}>
          ¿Primera vez? Creá tu usuario
        </button>
      </Show>
    </form>
  );
}
