import { Show, createSignal, onMount } from "solid-js";
import { getNovedad } from "../../services/api";
import { uiState } from "../../store/uiStore";
import NovedadCover from "../Layout/NovedadCover";

function formatFecha(fecha) {
  if (!fecha) return "";
  const d = new Date(`${fecha}T00:00:00`);
  if (Number.isNaN(d.getTime())) return fecha;
  return d.toLocaleDateString("es-AR", { day: "numeric", month: "long", year: "numeric" });
}

export default function NotaPage(props) {
  const seed = () => uiState.payload || null;
  const [nota, setNota] = createSignal(seed());
  const [error, setError] = createSignal("");

  onMount(async () => {
    const id = seed()?.id;
    if (!id) {
      setError("No encontramos esa novedad.");
      return;
    }
    try {
      const data = await getNovedad(id);
      setNota(data);
    } catch {
      if (!seed()?.titulo) setError("No se pudo cargar la nota.");
    }
  });

  return (
    <section class="panel-servicios nota-page">
      <button type="button" class="nav-btn" onClick={() => props.onBack?.()}>
        ← Volver a novedades
      </button>
      <Show when={!error()} fallback={<p class="muted">{error()}</p>}>
        <Show when={nota()} fallback={<p class="muted">Cargando…</p>}>
          {(n) => (
            <article class="nota-article">
              <Show when={n().imagen}>
                <NovedadCover class="nota-cover" imagen={n().imagen} />
              </Show>
              <time>{formatFecha(n().fecha)}</time>
              <h2>{n().titulo}</h2>
              <p class="nota-cuerpo">{n().texto}</p>
            </article>
          )}
        </Show>
      </Show>
    </section>
  );
}
