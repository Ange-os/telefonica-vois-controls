import { For } from "solid-js";

const SERVICIOS = [
  { id: "viajes", label: "Turismo", hint: "Decí “quiero ver turismo”" },
  { id: "guia_telefonica", label: "Guía Telefónica", hint: "Decí “abrir la guía telefónica”" },
  { id: "streaming", label: "Merlo TV", hint: "Decí “ver Merlo TV”" },
  { id: "cuenta", label: "Mi cuenta", hint: "Iniciá sesión y pedí saldo o facturas" },
];

export default function HomeServicios(props) {
  return (
    <section class="panel-servicios">
      <h2>Servicios</h2>
      <p class="muted">El chat abre cada panel según lo que pidas.</p>
      <ul class="servicios-grid">
        <For each={SERVICIOS}>
          {(s) => (
            <li>
              <button type="button" class="servicio-card" onClick={() => props.onSelect?.(s.id)}>
                <strong>{s.label}</strong>
                <span>{s.hint}</span>
              </button>
            </li>
          )}
        </For>
      </ul>
    </section>
  );
}
