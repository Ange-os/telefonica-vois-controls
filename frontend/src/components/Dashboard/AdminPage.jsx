import { Show, createEffect, createSignal, onMount } from "solid-js";
import {
  adminActualizarNovedad,
  adminCrearGuiaContacto,
  adminCrearNovedad,
  adminCrearViaje,
  adminGuiaContactos,
  adminNovedades,
  adminReclamos,
  adminSubirImagenNovedad,
  adminViajes,
} from "../../services/api";
import { uiState } from "../../store/uiStore";
import AccordionList from "../Layout/AccordionList";
import NovedadCover from "../Layout/NovedadCover";
import MetricasAgente from "./MetricasAgente";

function imagenFile(imagen) {
  if (!imagen) return "";
  return String(imagen).split("/").pop() || "";
}

function slugify(text) {
  return String(text)
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 80);
}

export default function AdminPage() {
  const [reclamos, setReclamos] = createSignal([]);
  const [contactos, setContactos] = createSignal([]);
  const [viajes, setViajes] = createSignal([]);
  const [titulo, setTitulo] = createSignal("");
  const [texto, setTexto] = createSignal("");
  const [fecha, setFecha] = createSignal("");
  const [imagen, setImagen] = createSignal("");
  const [uploading, setUploading] = createSignal(false);
  const [editId, setEditId] = createSignal(null);
  const [novedades, setNovedades] = createSignal([]);
  const [msg, setMsg] = createSignal("");
  const [error, setError] = createSignal("");

  const [gNombre, setGNombre] = createSignal("");
  const [gTelefono, setGTelefono] = createSignal("");
  const [gDireccion, setGDireccion] = createSignal("");

  const [vSlug, setVSlug] = createSignal("");
  const [vTitulo, setVTitulo] = createSignal("");
  const [vSubtitulo, setVSubtitulo] = createSignal("");
  const [vFecha, setVFecha] = createSignal("");
  const [vAereos, setVAereos] = createSignal("");
  const [vIncluye, setVIncluye] = createSignal("");
  const [vPortada, setVPortada] = createSignal("");
  const [vImgs, setVImgs] = createSignal("");

  const section = () => uiState.payload?.section || null;
  const expand = () => !!uiState.payload?.expand;
  const openKey = () => uiState.payload?.focusTick || 0;

  async function load() {
    setError("");
    try {
      const [r, g, v, n] = await Promise.all([
        adminReclamos(),
        adminGuiaContactos(),
        adminViajes(),
        adminNovedades(),
      ]);
      setReclamos(r);
      setContactos(g);
      setViajes(v);
      setNovedades(n);
    } catch (e) {
      setError(e.message || "Error cargando admin");
    }
  }

  onMount(load);

  createEffect(() => {
    const sec = section();
    const tick = uiState.payload?.focusTick;
    if (!sec) return;
    requestAnimationFrame(() => {
      document.getElementById(sec)?.scrollIntoView({ behavior: "smooth", block: "start" });
      if (sec === "admin-novedad" || sec === "admin-viajes" || sec === "admin-guia") {
        document.querySelector(`#${sec} input`)?.focus?.();
      }
    });
    void tick;
  });

  function resetForm() {
    setEditId(null);
    setTitulo("");
    setTexto("");
    setFecha("");
    setImagen("");
  }

  function editarNovedad(n) {
    setEditId(n.id);
    setTitulo(n.titulo || "");
    setTexto(n.texto || "");
    setFecha(n.fecha || "");
    setImagen(n.imagen || "");
    setMsg("");
    document.getElementById("admin-novedad")?.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  async function onImagenFile(e) {
    const file = e.currentTarget.files?.[0];
    e.currentTarget.value = "";
    if (!file) return;
    setUploading(true);
    setError("");
    try {
      const data = await adminSubirImagenNovedad(file);
      setImagen(data.url || data.imagen || "");
      setMsg("Imagen cargada. Publicá o guardá para asociarla a la novedad.");
    } catch (err) {
      setError(err.message || "No se pudo subir la imagen");
    } finally {
      setUploading(false);
    }
  }

  async function guardarNovedad(e) {
    e.preventDefault();
    setError("");
    try {
      const payload = {
        titulo: titulo(),
        texto: texto(),
        fecha: fecha() || undefined,
        imagen: imagen() || undefined,
      };
      if (editId()) {
        await adminActualizarNovedad(editId(), payload);
        setMsg("Novedad actualizada.");
      } else {
        await adminCrearNovedad(payload);
        setMsg("Novedad publicada.");
      }
      resetForm();
      await load();
    } catch (err) {
      setError(err.message || "No se pudo guardar la novedad");
    }
  }

  async function guardarContacto(e) {
    e.preventDefault();
    setError("");
    try {
      await adminCrearGuiaContacto({
        nombre: gNombre(),
        telefono: gTelefono() || undefined,
        direccion: gDireccion(),
      });
      setGNombre("");
      setGTelefono("");
      setGDireccion("");
      setMsg("Contacto agregado a la Guía Telefónica.");
      await load();
    } catch (err) {
      setError(err.message || "No se pudo guardar el contacto");
    }
  }

  async function guardarViaje(e) {
    e.preventDefault();
    setError("");
    const tit = vTitulo().trim();
    const slug = (vSlug() || slugify(tit)).trim();
    if (!slug || !tit) {
      setError("Título y slug son obligatorios");
      return;
    }
    try {
      await adminCrearViaje({
        slug,
        titulo: tit,
        subtitulo: vSubtitulo() || undefined,
        fecha_texto: vFecha() || undefined,
        aereos_texto: vAereos() || undefined,
        incluye: vIncluye()
          .split("\n")
          .map((s) => s.trim())
          .filter(Boolean),
        imagen_portada: vPortada() || undefined,
        imagenes: vImgs()
          .split("\n")
          .map((s) => s.trim())
          .filter(Boolean),
      });
      setVSlug("");
      setVTitulo("");
      setVSubtitulo("");
      setVFecha("");
      setVAereos("");
      setVIncluye("");
      setVPortada("");
      setVImgs("");
      setMsg("Paquete de turismo publicado.");
      await load();
    } catch (err) {
      setError(err.message || "No se pudo guardar el viaje");
    }
  }

  return (
    <section class="perfil-page admin-page">
      <h2>Panel administración</h2>
      <p class="muted">Reclamos, Guía Telefónica, turismo y novedades.</p>
      <Show when={error()}>
        <p class="form-error">{error()}</p>
      </Show>
      <Show when={msg()}>
        <p class="muted">{msg()}</p>
      </Show>

      <MetricasAgente />

      <AccordionList
        id="admin-reclamos"
        title="Reclamos"
        items={reclamos()}
        empty="Sin reclamos."
        forceOpen={expand() && section() === "admin-reclamos"}
        openKey={openKey()}
        render={(r) => (
          <li>
            <strong>
              #{r.id} — {r.nombre} {r.apellido}
            </strong>
            <p>{r.reclamo}</p>
            <p class="muted">
              {r.direccion}
              {r.referencia ? ` (${r.referencia})` : ""}
            </p>
            <div class="acciones-factura">
              <Show when={r.maps_url}>
                <a class="nav-btn" href={r.maps_url} target="_blank" rel="noreferrer">
                  Google Maps
                </a>
              </Show>
              <Show when={r.whatsapp_url}>
                <a class="nav-btn" href={r.whatsapp_url} target="_blank" rel="noreferrer">
                  WhatsApp
                </a>
              </Show>
            </div>
          </li>
        )}
      />

      <form class="login-form" id="admin-guia" onSubmit={guardarContacto}>
        <h3>Guía Telefónica — nuevo contacto</h3>
        <label>
          Nombre
          <input value={gNombre()} onInput={(e) => setGNombre(e.currentTarget.value)} required />
        </label>
        <label>
          Teléfono
          <input value={gTelefono()} onInput={(e) => setGTelefono(e.currentTarget.value)} />
        </label>
        <label>
          Dirección
          <input value={gDireccion()} onInput={(e) => setGDireccion(e.currentTarget.value)} required />
        </label>
        <button type="submit">Agregar contacto</button>
      </form>

      <AccordionList
        id="admin-guia-list"
        title="Contactos en guía"
        items={contactos()}
        empty="Sin contactos."
        forceOpen={expand() && section() === "admin-guia"}
        openKey={openKey()}
        render={(c) => (
          <li>
            <strong>{c.nombre}</strong>
            <p class="muted">
              {c.telefono || "—"} · {c.direccion}
            </p>
          </li>
        )}
      />

      <form class="login-form" id="admin-viajes" onSubmit={guardarViaje}>
        <h3>Turismo — nuevo paquete</h3>
        <label>
          Título
          <input
            value={vTitulo()}
            onInput={(e) => {
              setVTitulo(e.currentTarget.value);
              if (!vSlug()) setVSlug(slugify(e.currentTarget.value));
            }}
            required
          />
        </label>
        <label>
          Slug (carpeta en /assets/turismo/)
          <input value={vSlug()} onInput={(e) => setVSlug(e.currentTarget.value)} required />
        </label>
        <label>
          Subtítulo / fecha visible
          <input value={vSubtitulo()} onInput={(e) => setVSubtitulo(e.currentTarget.value)} />
        </label>
        <label>
          Fecha (texto libre)
          <input value={vFecha()} onInput={(e) => setVFecha(e.currentTarget.value)} />
        </label>
        <label>
          Aéreos
          <input value={vAereos()} onInput={(e) => setVAereos(e.currentTarget.value)} />
        </label>
        <label>
          Incluye (una línea por ítem)
          <textarea rows="5" value={vIncluye()} onInput={(e) => setVIncluye(e.currentTarget.value)} />
        </label>
        <label>
          Imagen portada (ej. aruba-2027/portada.jpg)
          <input value={vPortada()} onInput={(e) => setVPortada(e.currentTarget.value)} />
        </label>
        <label>
          Imágenes chicas (1 por línea: slug/1.jpg …)
          <textarea rows="3" value={vImgs()} onInput={(e) => setVImgs(e.currentTarget.value)} />
        </label>
        <button type="submit">Publicar paquete</button>
      </form>

      <AccordionList
        id="admin-viajes-list"
        title="Paquetes publicados"
        items={viajes()}
        empty="Sin paquetes."
        forceOpen={expand() && section() === "admin-viajes"}
        openKey={openKey()}
        render={(v) => (
          <li>
            <strong>{v.titulo}</strong>
            <p class="muted">
              {v.slug} · {v.subtitulo}
            </p>
          </li>
        )}
      />

      <form class="login-form" id="admin-novedad" onSubmit={guardarNovedad}>
        <h3>{editId() ? "Editar novedad" : "Nueva novedad"}</h3>
        <label>
          Título
          <input value={titulo()} onInput={(e) => setTitulo(e.currentTarget.value)} required />
        </label>
        <label>
          Fecha
          <input type="date" value={fecha()} onInput={(e) => setFecha(e.currentTarget.value)} />
        </label>
        <label>
          Imagen
          <input type="file" accept="image/jpeg,image/png,image/webp,image/gif" onChange={onImagenFile} />
        </label>
        <Show when={uploading()}>
          <p class="muted">Subiendo imagen…</p>
        </Show>
        <Show when={imagen()}>
          <div class="novedad-preview">
            <NovedadCover class="novedad-preview-cover" imagen={imagen()} />
            <p class="muted">{imagenFile(imagen())}</p>
            <button type="button" class="text-btn" onClick={() => setImagen("")}>
              Quitar imagen
            </button>
          </div>
        </Show>
        <label>
          Descripción / nota
          <textarea rows="4" value={texto()} onInput={(e) => setTexto(e.currentTarget.value)} required />
        </label>
        <div class="novedad-edit-actions">
          <button type="submit" disabled={uploading()}>
            {editId() ? "Guardar cambios" : "Publicar"}
          </button>
          <Show when={editId()}>
            <button type="button" class="nav-btn" onClick={resetForm}>
              Cancelar
            </button>
          </Show>
        </div>
      </form>

      <AccordionList
        id="admin-novedades"
        title="Novedades publicadas"
        items={novedades()}
        empty="Sin novedades."
        forceOpen={expand() && section() === "admin-novedades"}
        openKey={openKey()}
        render={(n) => (
          <li>
            <strong>{n.titulo}</strong>
            <p class="muted">
              {n.fecha}
              {n.imagen ? ` · ${imagenFile(n.imagen)}` : ""}
            </p>
            <div class="acciones-factura">
              <button type="button" class="nav-btn" onClick={() => editarNovedad(n)}>
                Editar
              </button>
            </div>
          </li>
        )}
      />
    </section>
  );
}
