import { createSignal, onMount } from "solid-js";

const PLACEHOLDER = "/assets/servicios/turismo.png";

function turismoAssetPath(relativePath) {
  if (!relativePath) return "";
  const clean = String(relativePath)
    .replace(/^\/assets\/turismo\//, "")
    .replace(/^\//, "");
  const encoded = clean.split("/").map((part) => encodeURIComponent(part)).join("/");
  return `/assets/turismo/${encoded}`;
}

function portadaCandidates(slug) {
  const base = turismoAssetPath(slug);
  return [
    `${base}/portada.jpg`,
    `${base}/portada.jpeg`,
    `${base}/portada.png`,
    `${base}/portada.webp`,
  ];
}

function thumbCandidates(slug, variant) {
  const base = turismoAssetPath(slug);
  const n = String(variant);
  return [`${base}/${n}.jpg`, `${base}/${n}.jpeg`, `${base}/${n}.png`, `${base}/${n}.webp`];
}

function buildCandidates(src, slug, variant) {
  const list = [];
  if (src) {
    list.push(turismoAssetPath(src));
    if (String(src).startsWith("/")) list.push(src);
  }
  if (slug) {
    if (variant === "portada") list.push(...portadaCandidates(slug));
    else list.push(...thumbCandidates(slug, variant));
  }
  list.push(PLACEHOLDER);
  return [...new Set(list)];
}

export default function TurismoCover(props) {
  const [idx, setIdx] = createSignal(0);
  const candidates = () => buildCandidates(props.src, props.slug, props.variant || "portada");

  onMount(() => setIdx(0));

  function onError() {
    const next = idx() + 1;
    if (next < candidates().length) setIdx(next);
  }

  return (
    <img
      class={props.class}
      src={candidates()[idx()]}
      alt={props.alt || ""}
      loading="lazy"
      onError={onError}
    />
  );
}
