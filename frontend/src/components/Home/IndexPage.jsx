import Carousel from "./Carousel";
import CooperativaBlock from "./CooperativaBlock";
import Novedades from "./Novedades";
import PacksInternet from "./PacksInternet";
import ServiciosGrid from "./ServiciosGrid";
import Ubicacion from "./Ubicacion";

export default function IndexPage(props) {
  return (
    <div class="index-page">
      <Carousel onSelectServicio={props.onSelectServicio} onOpenChat={props.onOpenChat} />
      <ServiciosGrid onSelect={props.onSelectServicio} />
      <PacksInternet />
      <CooperativaBlock />
      <Novedades onOpenNota={props.onOpenNota} />
      <Ubicacion />
    </div>
  );
}
