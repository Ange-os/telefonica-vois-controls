import { For, Show, createEffect, createSignal, onMount } from "solid-js";
import { getMisReclamos, getToken } from "../../services/api";
import { userState } from "../../store/userStore";
import { uiState } from "../../store/uiStore";
import { downloadBoletaFile } from "../../utils/boletas";
import BeneficiosBanner from "../Layout/BeneficiosBanner";
import { FoldBlock } from "../Layout/AccordionList";

function formatFecha(value) {
  if (!value) return "—";
  const d = String(value).slice(0, 10);
  const [y, m, day] = d.split("-");
  if (!y || !m || !day) return d;
  return `${day}/${m}/${y}`;
}

export default function PerfilPage(props) {
  const [reclamos, setReclamos] = createSignal([]);
  const [tramitesError, setTramitesError] = createSignal("");

  const deudas = () =>
    (userState.facturas || []).filter((f) => f.estado === "pendiente" || f.estado === "vencida");

  const esAdmin = () => (userState.user?.rol || "socio") === "admin";
  const section = () => uiState.payload?.section || null;
  const expand = () => !!uiState.payload?.expand;
  const openKey = () => uiState.payload?.focusTick || 0;

  async function loadTramites() {
    if (!getToken() || esAdmin()) return;
    setTramitesError("");
    try {
      const [r] = await Promise.all([getMisReclamos()]);
      setReclamos(r || []);
    } catch (e) {
      setTramitesError(e.message || "No se pudieron cargar los trámites");
    }
  }

  onMount(loadTramites);

  createEffect(() => {
    const payload = uiState.payload;
    if (payload?.reclamos) setReclamos(payload.reclamos);
  });

  createEffect(() => {
    const sec = section();
    const tick = openKey();
    if (!sec) return;
    requestAnimationFrame(() => {
      document.getElementById(sec)?.scrollIntoView({ behavior: "smooth", block: "start" });
    });
    void tick;
  });

  function openBoleta(id, periodo) {
    downloadBoletaFile(id, periodo).catch(() => alert("No se pudo descargar la boleta"));
  }

  function pedirPago(id) {
    props.onPedirPago?.(id);
  }

  return (
    <section class="perfil-page">
      <h2>Mi perfil</h2>
      <BeneficiosBanner />
      <Show when={userState.user} fallback={<p class="muted">Iniciá sesión para ver tu perfil.</p>}>
        {(u) => (
          <dl class="info-grid">
            <Show when={u().rol === "user" || u().nro_cuenta}>
              <div>
                <dt>Nro. de cuenta</dt>
                <dd>{u().nro_cuenta || "—"}</dd>
              </div>
            </Show>
            <div>
              <dt>{u().rol === "user" ? "Usuario" : "Socio"}</dt>
              <dd>{u().rol === "user" ? u().username || u().nro_socio : u().nro_socio}</dd>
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
              <dt>Rol</dt>
              <dd>{u().rol === "user" ? "Usuario" : u().rol || "socio"}</dd>
            </div>
            <div class="saldo-block">
              <dt>Saldo / deuda</dt>
              <dd>${Number(u().saldo).toFixed(2)}</dd>
            </div>
          </dl>
        )}
      </Show>

      <FoldBlock
        id="perfil-deudas"
        title="Deudas y facturas"
        forceOpen={expand() && section() === "perfil-deudas"}
        openKey={openKey()}
      >
        <Show
          when={(userState.facturas || []).length}
          fallback={<p class="muted">No hay facturas.</p>}
        >
          <table>
            <thead>
              <tr>
                <th>Período</th>
                <th>Monto</th>
                <th>Estado</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              <For each={userState.facturas}>
                {(f) => (
                  <tr>
                    <td>{f.periodo}</td>
                    <td>${Number(f.monto).toFixed(2)}</td>
                    <td>
                      <span class={`estado estado-${f.estado}`}>{f.estado}</span>
                    </td>
                    <td class="acciones-factura">
                      <button type="button" class="nav-btn" onClick={() => openBoleta(f.id, f.periodo)}>
                        Descargar boleta
                      </button>
                      <Show when={f.estado !== "pagada"}>
                        <button type="button" class="nav-btn" onClick={() => pedirPago(f.id)}>
                          Pedir pago en chat
                        </button>
                      </Show>
                    </td>
                  </tr>
                )}
              </For>
            </tbody>
          </table>
        </Show>
        <Show when={deudas().length === 0 && (userState.facturas || []).length}>
          <p class="muted">No hay deudas pendientes.</p>
        </Show>
      </FoldBlock>

      <Show when={userState.user && !esAdmin()}>
        <FoldBlock
          id="perfil-tramites"
          title="Trámites"
          forceOpen={expand() && section() === "perfil-tramites"}
          openKey={openKey()}
        >
          <Show when={tramitesError()}>
            <p class="form-error">{tramitesError()}</p>
          </Show>

          <h4 class="tramites-sub">Reclamos</h4>
          <Show when={reclamos().length} fallback={<p class="muted">No tenés reclamos cargados.</p>}>
            <ul class="admin-list">
              <For each={reclamos()}>
                {(r) => (
                  <li>
                    <strong>#{r.id}</strong>
                    <p>{r.reclamo}</p>
                    <p class="muted">{r.direccion}</p>
                    <p>
                      <span class={`estado estado-${r.estado}`}>{r.estado}</span>
                      <span class="muted"> · {formatFecha(r.fecha_creacion)}</span>
                    </p>
                  </li>
                )}
              </For>
            </ul>
          </Show>
        </FoldBlock>
      </Show>
    </section>
  );
}
