import { createSignal } from "solid-js";

function IconEye() {
  return (
    <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">
      <path
        fill="none"
        stroke="currentColor"
        stroke-width="1.8"
        d="M2.5 12s3.5-6.5 9.5-6.5S21.5 12 21.5 12s-3.5 6.5-9.5 6.5S2.5 12 2.5 12z"
      />
      <circle cx="12" cy="12" r="2.8" fill="none" stroke="currentColor" stroke-width="1.8" />
    </svg>
  );
}

function IconEyeOff() {
  return (
    <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">
      <path
        fill="none"
        stroke="currentColor"
        stroke-width="1.8"
        stroke-linecap="round"
        d="M3 3l18 18M10.6 10.6A2.8 2.8 0 0 0 12 15.8a2.8 2.8 0 0 0 2.4-1.4M6.7 6.7C4.6 8.1 3.1 10 2.5 12c0 0 3.5 6.5 9.5 6.5 1.8 0 3.4-.5 4.7-1.3M9.9 5.3A10.4 10.4 0 0 1 12 4.5c6 0 9.5 6.5 9.5 6.5a10.8 10.8 0 0 1-2.2 3.1"
      />
    </svg>
  );
}

export default function PasswordInput(props) {
  const [visible, setVisible] = createSignal(false);

  return (
    <div class="password-field">
      <input
        type={visible() ? "text" : "password"}
        value={props.value}
        onInput={props.onInput}
        required={props.required}
        autocomplete={props.autocomplete}
        placeholder={props.placeholder}
        id={props.id}
        name={props.name}
      />
      <button
        type="button"
        class="password-toggle"
        aria-label={visible() ? "Ocultar contraseña" : "Mostrar contraseña"}
        aria-pressed={visible()}
        onClick={() => setVisible((v) => !v)}
      >
        {visible() ? <IconEyeOff /> : <IconEye />}
      </button>
    </div>
  );
}
