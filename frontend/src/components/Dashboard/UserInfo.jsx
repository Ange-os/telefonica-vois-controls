import { For, Show } from "solid-js";
import { userState } from "../../store/userStore";

export default function UserInfo() {
  return (
    <section class="user-info">
      <h2>Tu cuenta</h2>
      <Show when={userState.user} fallback={<p class="muted">Sin datos de socio.</p>}>
        {(u) => (
          <dl class="info-grid">
            <div>
              <dt>Socio</dt>
              <dd>{u().nro_socio}</dd>
            </div>
            <div>
              <dt>Nombre</dt>
              <dd>{u().nombre}</dd>
            </div>
            <div>
              <dt>Plan</dt>
              <dd>{u().plan || "—"}</dd>
            </div>
            <div>
              <dt>Email</dt>
              <dd>{u().email}</dd>
            </div>
            <div class="saldo-block">
              <dt>Saldo</dt>
              <dd>${Number(u().saldo).toFixed(2)}</dd>
            </div>
          </dl>
        )}
      </Show>

      <Show when={userState.saldo?.proximos_vencimientos?.length}>
        <div class="vencimientos">
          <h3>Próximos vencimientos</h3>
          <ul>
            <For each={userState.saldo.proximos_vencimientos}>
              {(v) => (
                <li>
                  {v.periodo}: ${Number(v.monto).toFixed(2)} ({v.estado})
                </li>
              )}
            </For>
          </ul>
        </div>
      </Show>
    </section>
  );
}
