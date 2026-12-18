import { For, Show, createSignal, onMount } from "solid-js";
import PasswordInput from "./PasswordInput";

export default function DynamicForm(props) {
  const campos = () => props.formulario?.campos || [];
  const inicial = { ...(props.formulario?.valores || {}) };
  const [values, setValues] = createSignal(inicial);
  const prellenado = (name) => !!inicial[name];
  let formRef;

  // Con datos dictados por voz: foco en el primer campo obligatorio que falta
  onMount(() => {
    if (!Object.keys(inicial).length) return;
    const faltante = campos().find((c) => c.required && c.type !== "geolocation" && !inicial[c.name]);
    if (faltante) formRef?.querySelector(`[name="${faltante.name}"]`)?.focus();
  });
  const [geoStatus, setGeoStatus] = createSignal("");
  const [error, setError] = createSignal("");
  const [loading, setLoading] = createSignal(false);

  function setField(name, value) {
    setValues((v) => ({ ...v, [name]: value }));
  }

  function useGeo() {
    if (!navigator.geolocation) {
      setGeoStatus("Geolocalización no disponible en este navegador.");
      return;
    }
    setGeoStatus("Obteniendo ubicación…");
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setValues((v) => ({
          ...v,
          latitud: pos.coords.latitude,
          longitud: pos.coords.longitude,
        }));
        setGeoStatus(
          `Ubicación: ${pos.coords.latitude.toFixed(5)}, ${pos.coords.longitude.toFixed(5)}`
        );
      },
      () => setGeoStatus("No se pudo obtener la ubicación (permiso denegado o error)."),
      { enableHighAccuracy: true, timeout: 12000 }
    );
  }

  async function submit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const payload = { ...values() };
      for (const c of campos()) {
        if (c.required && c.type !== "geolocation" && !payload[c.name]) {
          throw new Error(`Completá: ${c.label}`);
        }
      }
      await props.onSubmit(payload);
    } catch (err) {
      setError(err.message || "Error al enviar");
    } finally {
      setLoading(false);
    }
  }

  return (
    <form class="login-form dynamic-form" onSubmit={submit} ref={formRef}>
      <p class="login-form-title">{props.contenido || "Completá el formulario"}</p>
      <For each={campos()}>
        {(c) => (
          <Show
            when={c.type !== "geolocation"}
            fallback={
              <div class="geo-field">
                <button type="button" class="nav-btn" onClick={useGeo}>
                  {c.label || "Usar mi ubicación"}
                </button>
                <Show when={geoStatus()}>
                  <p class="muted">{geoStatus()}</p>
                </Show>
              </div>
            }
          >
            <label classList={{ "campo-prellenado": prellenado(c.name) }}>
              {c.label}
              <Show
                when={c.type === "textarea"}
                fallback={
                  <Show
                    when={c.type === "password"}
                    fallback={
                      <input
                        name={c.name}
                        type={c.type || "text"}
                        required={!!c.required}
                        value={values()[c.name] || ""}
                        onInput={(e) => setField(c.name, e.currentTarget.value)}
                      />
                    }
                  >
                    <PasswordInput
                      required={!!c.required}
                      value={values()[c.name] || ""}
                      onInput={(e) => setField(c.name, e.currentTarget.value)}
                      autocomplete="current-password"
                    />
                  </Show>
                }
              >
                <textarea
                  name={c.name}
                  required={!!c.required}
                  rows="3"
                  value={values()[c.name] || ""}
                  onInput={(e) => setField(c.name, e.currentTarget.value)}
                />
              </Show>
            </label>
          </Show>
        )}
      </For>
      {error() && <p class="form-error">{error()}</p>}
      <button type="submit" disabled={loading()}>
        {loading() ? "Enviando…" : "Enviar"}
      </button>
    </form>
  );
}
