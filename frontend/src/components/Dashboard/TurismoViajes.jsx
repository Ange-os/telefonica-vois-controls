import { For, Show, createSignal, onMount } from "solid-js";
import { WHATSAPP_TURISMO, servicioByKey } from "../../data/siteContent";
import { listViajes } from "../../services/api";
import { setVista } from "../../store/uiStore";
import TurismoCover from "../Layout/TurismoCover";

export default function TurismoViajes(props) {
  const [viajes, setViajes] = createSignal(props.data?.viajes || []);
  const [error, setError] = createSignal("");

  async function load() {
    if (props.data?.viajes?.length) return;
    setError("");
    try {
      setViajes(await listViajes());
    } catch (e) {
      setError(e.message || "No se pudieron cargar los viajes");
    }
  }

  onMount(load);

  function openViaje(v) {
    setVista("viaje", { viajeId: v.id, viajes: viajes() });
  }

  return (
    <section
      class="panel-servicios servicio-page turismo-page"
      classList={{ "has-hero": true }}
      style={{ "background-image": `url("${servicioByKey("viajes")?.image || ""}")` }}
    >
      <h2>Turismo cooperativa</h2>
      <p class="muted">
        Siempre un viaje a tu medida · Poeta Agüero 770, planta baja of. 1 · Lun–Vie 08:00–14:30 ·
        WhatsApp 2665-016854
      </p>
      <Show when={error()}>
        <p class="form-error">{error()}</p>
      </Show>
      <Show when={viajes().length} fallback={<p class="muted">No hay paquetes publicados.</p>}>
        <div class="viajes-grid">
          <For each={viajes()}>
            {(v) => (
              <button type="button" class="viaje-card" onClick={() => openViaje(v)}>
                <TurismoCover class="viaje-card-cover" src={v.imagen_portada} slug={v.slug} variant="portada" />
                <div class="viaje-card-body">
                  <h3>{v.titulo}</h3>
                  <p class="muted">{v.subtitulo}</p>
                </div>
              </button>
            )}
          </For>
        </div>
      </Show>
      <p class="muted turismo-wa">
        Consultas:{" "}
        <a
          href={`https://wa.me/${WHATSAPP_TURISMO}`}
          target="_blank"
          rel="noreferrer"
          class="btn-whatsapp"
        >
          WhatsApp Turismo
        </a>
      </p>
    </section>
  );
}
