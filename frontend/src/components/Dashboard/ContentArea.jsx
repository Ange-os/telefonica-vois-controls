import { Match, Show, Switch } from "solid-js";
import { uiState } from "../../store/uiStore";
import IndexPage from "../Home/IndexPage";
import AdminPage from "./AdminPage";
import CanalStreaming from "./CanalStreaming";
import GuiaTelefonica from "./GuiaTelefonica";
import NotaPage from "./NotaPage";
import PerfilPage from "./PerfilPage";
import ServicioPage from "./ServicioPage";
import TurismoViajes from "./TurismoViajes";
import ViajeDetail from "./ViajeDetail";

const SERVICIO_VISTAS = ["telefonia", "internet", "television", "gnc", "gas", "sepelio"];

export default function ContentArea(props) {
  return (
    <div class="content-area">
      <Show when={uiState.vista} keyed>
        {(_vista) => (
          <div class="vista-enter">
            <Switch
              fallback={
                <IndexPage
                  onSelectServicio={props.onSelectServicio}
                  onOpenChat={props.onOpenChat}
                  onOpenNota={props.onOpenNota}
                />
              }
            >
              <Match when={uiState.vista === "home"}>
                <IndexPage
                  onSelectServicio={props.onSelectServicio}
                  onOpenChat={props.onOpenChat}
                  onOpenNota={props.onOpenNota}
                />
              </Match>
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
              <Match when={uiState.vista === "perfil" || uiState.vista === "cuenta"}>
                <PerfilPage onPedirPago={props.onPedirPago} />
              </Match>
              <Match when={uiState.vista === "admin"}>
                <AdminPage />
              </Match>
              <Match when={SERVICIO_VISTAS.includes(uiState.vista)}>
                <ServicioPage vista={uiState.vista} />
              </Match>
              <Match when={uiState.vista === "novedad"}>
                <NotaPage onBack={props.onBackNovedades} />
              </Match>
              <Match when={uiState.vista === "faq"}>
                <IndexPage
                  onSelectServicio={props.onSelectServicio}
                  onOpenChat={props.onOpenChat}
                  onOpenNota={props.onOpenNota}
                />
              </Match>
            </Switch>
          </div>
        )}
      </Show>
    </div>
  );
}
