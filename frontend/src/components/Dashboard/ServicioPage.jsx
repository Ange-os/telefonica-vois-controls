import { Show } from "solid-js";
import { SERVICIO_PAGINAS, servicioByKey } from "../../data/siteContent";
import SepelioCarousel from "./SepelioCarousel";

export default function ServicioPage(props) {
  const page = () => SERVICIO_PAGINAS[props.vista] || null;
  const bg = () => servicioByKey(props.vista)?.image || "";
  const isSepelio = () => props.vista === "sepelio";

  return (
    <Show
      when={page()}
      fallback={
        <section class="panel-servicios">
          <h2>Servicio</h2>
          <p class="muted">No hay contenido demo para esta vista.</p>
        </section>
      }
    >
      {(p) => (
        <section
          class="panel-servicios servicio-page"
          classList={{ "has-hero": !!bg(), "is-sepelio": isSepelio() }}
          style={bg() ? { "background-image": `url("${bg()}")` } : undefined}
        >
          <Show
            when={!isSepelio()}
            fallback={<SepelioCarousel />}
          >
            <h2>{p().titulo}</h2>
            <p class="lead">{p().lead}</p>
          </Show>
        </section>
      )}
    </Show>
  );
}
