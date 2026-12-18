import { For, Show, createSignal, onMount } from "solid-js";
import { adminMetricas } from "../../services/api";

/** Uso del asistente. Son contadores anónimos: no se guardan textos, audios ni datos personales. */
export default function MetricasAgente() {
  const [dias, setDias] = createSignal(30);
  const [data, setData] = createSignal(null);
  const [error, setError] = createSignal("");

  async function cargar(d) {
    setDias(d);
    setError("");
    try {
      setData(await adminMetricas(d));
    } catch (e) {
      setError(e.message || "No pude cargar las métricas");
    }
  }

  onMount(() => cargar(30));

  const maxTema = () => Math.max(1, ...(data()?.temas || []).map((t) => t.n));
  const maxDia = () => Math.max(1, ...(data()?.por_dia || []).map((d) => d.n));

  return (
    <section class="metricas-agente" id="admin-metricas">
      <header class="metricas-head">
        <h3>Uso del asistente</h3>
        <div class="metricas-rango" role="group" aria-label="Período">
          <For each={[7, 30, 90]}>
            {(d) => (
              <button type="button" class="nav-btn" classList={{ "is-active": dias() === d }} onClick={() => cargar(d)}>
                {d} días
              </button>
            )}
          </For>
        </div>
      </header>
      <Show when={error()}>
        <p class="form-error">{error()}</p>
      </Show>
      <Show when={data()}>
        {(d) => (
          <>
            <ul class="metricas-cards">
              <li><strong>{d().total}</strong><span>consultas</span></li>
              <li><strong>{d().pct_voz}%</strong><span>por voz</span></li>
              <li><strong>{d().minutos_audio}</strong><span>min de audio</span></li>
              <li><strong>{d().pct_fallback}%</strong><span>sin IA (respaldo)</span></li>
            </ul>
            <Show when={d().total > 0} fallback={<p class="muted">Todavía no hay consultas en este período.</p>}>
              <h4>Qué piden más</h4>
              <ul class="barras">
                <For each={d().temas}>
                  {(t) => (
                    <li>
                      <span class="barras-etiqueta">{t.tema.replaceAll("_", " ")}</span>
                      <span class="barras-barra" style={{ width: `${(100 * t.n) / maxTema()}%` }} />
                      <span class="barras-valor">{t.n}</span>
                    </li>
                  )}
                </For>
              </ul>
              <h4>Consultas por día</h4>
              <div class="barras-dias" role="img" aria-label="Consultas por día">
                <For each={d().por_dia}>
                  {(x) => (
                    <span
                      class="barras-dia"
                      title={`${x.dia}: ${x.n}`}
                      style={{ height: `${Math.max(6, (100 * x.n) / maxDia())}%` }}
                    />
                  )}
                </For>
              </div>
            </Show>
            <p class="muted">Solo contadores anónimos: no se guardan audios, textos ni datos personales.</p>
          </>
        )}
      </Show>
    </section>
  );
}
