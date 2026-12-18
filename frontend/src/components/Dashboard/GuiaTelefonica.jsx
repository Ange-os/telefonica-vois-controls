import { For, Show, createSignal, onMount } from "solid-js";
import { listGuiaContactos } from "../../services/api";
import { setVista } from "../../store/uiStore";

export default function GuiaTelefonica(props) {
  const [items, setItems] = createSignal(props.data?.contactos || props.data?.comercios || []);
  const [q, setQ] = createSignal("");
  const [error, setError] = createSignal("");

  async function load(query) {
    setError("");
    try {
      const rows = await listGuiaContactos(query);
      setItems(rows);
    } catch (e) {
      setError(e.message || "Error al buscar");
    }
  }

  onMount(() => {
    if (!items().length) load();
  });

  function search(e) {
    e.preventDefault();
    load(q());
  }

  function openContacto(c) {
    setVista("guia_telefonica", { contacto: c, contactos: items() });
  }

  const selected = () => props.data?.contacto;

  return (
    <section class="panel-servicios">
      <h2>Guía Telefónica</h2>
      <p class="muted">Directorio de contactos: nombre, teléfono y dirección.</p>
      <form class="chat-input" onSubmit={search}>
        <input
          type="search"
          placeholder="Buscar por nombre, teléfono o dirección…"
          value={q()}
          onInput={(e) => setQ(e.currentTarget.value)}
        />
        <button type="submit">Buscar</button>
      </form>
      <Show when={error()}>
        <p class="form-error">{error()}</p>
      </Show>

      <Show when={selected()}>
        {(c) => (
          <article class="guia-detalle">
            <button type="button" class="nav-btn" onClick={() => setVista("guia_telefonica", { contactos: items() })}>
              ← Volver al listado
            </button>
            <h3>{c().nombre}</h3>
            <dl class="info-grid guia-detalle-grid">
              <div>
                <dt>Teléfono</dt>
                <dd>{c().telefono || "—"}</dd>
              </div>
              <div>
                <dt>Dirección</dt>
                <dd>{c().direccion}</dd>
              </div>
            </dl>
          </article>
        )}
      </Show>

      <Show when={!selected()}>
        <Show when={items().length} fallback={<p class="muted">No hay contactos para mostrar.</p>}>
          <ul class="guia-list">
            <For each={items()}>
              {(c) => (
                <li>
                  <button type="button" class="guia-card" onClick={() => openContacto(c)}>
                    <strong>{c.nombre}</strong>
                    <p class="muted">{c.telefono || "Sin teléfono"}</p>
                    <p>{c.direccion}</p>
                  </button>
                </li>
              )}
            </For>
          </ul>
        </Show>
      </Show>
    </section>
  );
}
