import { For, Show } from "solid-js";
import { STREAMING_DEFAULT, servicioByKey } from "../../data/siteContent";

export default function CanalStreaming(props) {
  const stream = () => props.data?.streaming || STREAMING_DEFAULT;

  return (
    <section
      class="panel-servicios servicio-page"
      classList={{ "has-hero": true }}
      style={{ "background-image": `url("${servicioByKey("streaming")?.image || ""}")` }}
    >
      <h2>Merlo TV</h2>
      <Show when={stream()} fallback={<p class="muted">Sin datos de programación.</p>}>
        {(s) => (
          <>
            <div class="stream-now">
              <p class="brand-side">{s().canal}</p>
              <Show when={s().en_vivo}>
                <span class="badge-live">EN VIVO</span>
              </Show>
              <p>
                Ahora: <strong>{s().ahora}</strong>
              </p>
              <Show when={s().senales?.length}>
                <ul class="prog-list">
                  <For each={s().senales}>
                    {(sig) => (
                      <li>
                        <span class="hora">{sig.canal}</span>
                        <span>{sig.grilla}</span>
                      </li>
                    )}
                  </For>
                </ul>
              </Show>
              <p class="muted">
                Contacto: {s().telefono || "02656 – 476 122"} · Instagram{" "}
                {s().instagram || "@cooptelmerlo"}
              </p>
            </div>
            <h3>Programación</h3>
            <ul class="prog-list">
              <For each={s().programacion || []}>
                {(p) => (
                  <li>
                    <span class="hora">{p.hora}</span>
                    <span>
                      {p.titulo} <em>({p.genero})</em>
                    </span>
                  </li>
                )}
              </For>
            </ul>
          </>
        )}
      </Show>
    </section>
  );
}
