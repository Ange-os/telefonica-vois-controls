import { For, Show, createSignal, onMount } from "solid-js";
import { WHATSAPP_TURISMO } from "../../data/siteContent";
import { getViaje } from "../../services/api";
import { setVista } from "../../store/uiStore";
import TurismoCover from "../Layout/TurismoCover";

export default function ViajeDetail(props) {
  const [viaje, setViaje] = createSignal(null);
  const [error, setError] = createSignal("");
  const viajeId = () => props.data?.viajeId || props.data?.viaje?.id;

  onMount(async () => {
    const id = viajeId();
    if (!id) {
      setError("Paquete no indicado");
      return;
    }
    if (props.data?.viaje?.titulo) {
      setViaje(props.data.viaje);
      return;
    }
    setError("");
    try {
      setViaje(await getViaje(id));
    } catch (e) {
      setError(e.message || "No se pudo cargar el paquete");
    }
  });

  function volver() {
    setVista("viajes", { viajes: props.data?.viajes || [] });
  }

  function consultar() {
    const v = viaje();
    if (!v) return;
    const url =
      `https://wa.me/${WHATSAPP_TURISMO}?text=` +
      encodeURIComponent(`Hola, quiero consultar el paquete ${v.titulo}.`);
    window.open(url, "_blank", "noopener,noreferrer");
  }

  const thumbs = () => {
    const imgs = viaje()?.imagenes || [];
    return imgs.slice(0, 3);
  };

  return (
    <section class="panel-servicios turismo-detail">
      <button type="button" class="nav-btn" onClick={volver}>
        ← Volver a paquetes
      </button>
      <Show when={error()}>
        <p class="form-error">{error()}</p>
      </Show>
      <Show when={viaje()}>
        {(v) => (
          <>
            <div class="viaje-detail-hero">
              <TurismoCover
                class="viaje-detail-main"
                src={v().imagen_portada}
                slug={v().slug}
                variant="portada"
              />
              <Show when={thumbs().length}>
                <div class="viaje-detail-thumbs">
                  <For each={thumbs()}>
                    {(src, i) => (
                      <TurismoCover class="viaje-detail-thumb" src={src} slug={v().slug} variant={String(i() + 1)} />
                    )}
                  </For>
                </div>
              </Show>
            </div>
            <h2>{v().titulo}</h2>
            <p class="viaje-sub">{v().subtitulo || v().fecha_texto}</p>
            <Show when={v().aereos_texto}>
              <p class="viaje-aereos">{v().aereos_texto}</p>
            </Show>
            <Show when={(v().incluye || []).length}>
              <h3>Incluye:</h3>
              <ul class="viaje-incluye">
                <For each={v().incluye}>{(item) => <li>{item}</li>}</For>
              </ul>
            </Show>
            <button type="button" class="btn-whatsapp" onClick={consultar}>
              Consultar por WhatsApp
            </button>
          </>
        )}
      </Show>
    </section>
  );
}
