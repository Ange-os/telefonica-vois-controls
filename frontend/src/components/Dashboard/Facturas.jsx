import { For, Show } from "solid-js";
import { userState } from "../../store/userStore";

export default function Facturas() {
  return (
    <section class="facturas">
      <h2>Facturas</h2>
      <Show
        when={userState.facturas.length}
        fallback={<p class="muted">Todavía no hay facturas cargadas.</p>}
      >
        <table>
          <thead>
            <tr>
              <th>Período</th>
              <th>Monto</th>
              <th>Vencimiento</th>
              <th>Estado</th>
            </tr>
          </thead>
          <tbody>
            <For each={userState.facturas}>
              {(f) => (
                <tr>
                  <td>{f.periodo}</td>
                  <td>${Number(f.monto).toFixed(2)}</td>
                  <td>{f.vencimiento || "—"}</td>
                  <td>
                    <span class={`estado estado-${f.estado}`}>{f.estado}</span>
                  </td>
                </tr>
              )}
            </For>
          </tbody>
        </table>
      </Show>
    </section>
  );
}
