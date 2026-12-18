import { Match, Switch } from "solid-js";
import { uiState } from "../../store/uiStore";
import CanalStreaming from "./CanalStreaming";
import Facturas from "./Facturas";
import GuiaTelefonica from "./GuiaTelefonica";
import HomeServicios from "./HomeServicios";
import TurismoViajes from "./TurismoViajes";
import UserInfo from "./UserInfo";
import ViajeDetail from "./ViajeDetail";

export default function DynamicPanel(props) {
  return (
    <Switch fallback={<HomeServicios onSelect={props.onSelectServicio} />}>
      <Match when={uiState.vista === "viajes"}>
        <TurismoViajes data={uiState.payload} />
      </Match>
      <Match when={uiState.vista === "viaje"}>
        <ViajeDetail data={uiState.payload} />
      </Match>
      <Match when={uiState.vista === "guia_telefonica" || uiState.vista === "guia_comercial"}>
        <GuiaTelefonica data={uiState.payload} />
      </Match>
      <Match when={uiState.vista === "streaming"}>
        <CanalStreaming data={uiState.payload} />
      </Match>
      <Match when={uiState.vista === "cuenta"}>
        <>
          <UserInfo />
          <Facturas />
        </>
      </Match>
      <Match when={uiState.vista === "faq"}>
        <section class="panel-servicios">
          <h2>Información</h2>
          <p class="muted">Consultá horarios, planes o contacto por el chat.</p>
          <HomeServicios onSelect={props.onSelectServicio} />
        </section>
      </Match>
      <Match when={uiState.vista === "home"}>
        <HomeServicios onSelect={props.onSelectServicio} />
      </Match>
    </Switch>
  );
}
