import { Show, createSignal } from "solid-js";

export default function RecaptchaAnchor(props) {
  const checked = () => !!props.checked;

  return (
    <div class="rc-anchor rc-anchor-light rc-anchor-normal">
      <label class="recaptcha-anchor-label">
        <span class="rc-anchor-checkbox-holder">
          <input
            class="rc-anchor-checkbox"
            type="checkbox"
            checked={checked()}
            onChange={(e) => props.onChange?.(e.currentTarget.checked)}
            required={props.required}
          />
        </span>
        <span class="rc-anchor-checkbox-label">No soy un robot</span>
      </label>
      <div class="rc-anchor-logo-portrait" aria-hidden="true">
        <span class="rc-anchor-logo-img" />
        <span class="rc-anchor-logo-text">reCAPTCHA</span>
        <span class="rc-anchor-pt">Privacidad · Condiciones</span>
      </div>
    </div>
  );
}
