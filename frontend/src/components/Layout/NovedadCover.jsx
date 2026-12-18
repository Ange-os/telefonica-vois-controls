import { Show, createEffect, createSignal } from "solid-js";

const EXTS = [".jpg", ".jpeg", ".png", ".webp"];

function candidates(imagen) {
  if (!imagen) return [];
  let path = String(imagen).trim();
  if (!path) return [];
  if (path.startsWith("/media/") || path.startsWith("http")) {
    return [path];
  }
  if (!path.startsWith("/")) {
    path = `/assets/novedades/${path.replace(/^\/+/, "")}`;
  }
  const match = path.match(/^(.*?)(\.(png|jpe?g|webp|gif))?$/i);
  const base = match ? match[1] : path;
  const given = match?.[2]?.toLowerCase() || "";
  const order = given ? [given, ...EXTS.filter((e) => e !== given)] : EXTS;
  return [...new Set(order.map((ext) => `${base}${ext}`))];
}

export default function NovedadCover(props) {
  const [src, setSrc] = createSignal("");
  const [failed, setFailed] = createSignal(false);
  let tries = [];
  let idx = 0;

  createEffect(() => {
    tries = candidates(props.imagen);
    idx = 0;
    setFailed(false);
    setSrc(tries[0] || "");
  });

  function onError() {
    idx += 1;
    if (idx < tries.length) setSrc(tries[idx]);
    else setFailed(true);
  }

  return (
    <Show when={src() && !failed()}>
      <div class={props.class || "novedad-cover"}>
        <img src={src()} alt="" onError={onError} />
      </div>
    </Show>
  );
}
