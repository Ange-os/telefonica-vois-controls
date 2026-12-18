// Grabación de voz en el navegador. El audio vive solo en memoria: se convierte a
// WAV PCM 16 kHz mono (lo que acepta la API de voz) y se descarta al enviarlo.

const SAMPLE_RATE = 16000;
const UMBRAL_VOZ = 0.02; // RMS mínimo para considerar que hay voz
const MIMES = ["audio/webm;codecs=opus", "audio/mp4", "audio/webm", "audio/ogg;codecs=opus"];

export function soportaVoz() {
  return !!(
    typeof navigator !== "undefined" &&
    navigator.mediaDevices?.getUserMedia &&
    window.MediaRecorder &&
    (window.AudioContext || window.webkitAudioContext)
  );
}

function decodificar(ctx, buffer) {
  return new Promise((resolve, reject) => ctx.decodeAudioData(buffer, resolve, reject));
}

function codificarWav(samples) {
  const buf = new ArrayBuffer(44 + samples.length * 2);
  const v = new DataView(buf);
  const txt = (o, s) => [...s].forEach((c, i) => v.setUint8(o + i, c.charCodeAt(0)));
  txt(0, "RIFF");
  v.setUint32(4, 36 + samples.length * 2, true);
  txt(8, "WAVE");
  txt(12, "fmt ");
  v.setUint32(16, 16, true);
  v.setUint16(20, 1, true); // PCM
  v.setUint16(22, 1, true); // mono
  v.setUint32(24, SAMPLE_RATE, true);
  v.setUint32(28, SAMPLE_RATE * 2, true);
  v.setUint16(32, 2, true);
  v.setUint16(34, 16, true);
  txt(36, "data");
  v.setUint32(40, samples.length * 2, true);
  for (let i = 0; i < samples.length; i++) {
    const s = Math.max(-1, Math.min(1, samples[i]));
    v.setInt16(44 + i * 2, s < 0 ? s * 0x8000 : s * 0x7fff, true);
  }
  return new Blob([buf], { type: "audio/wav" });
}

async function aWav16k(blob) {
  const AC = window.AudioContext || window.webkitAudioContext;
  const ctx = new AC();
  try {
    const decoded = await decodificar(ctx, await blob.arrayBuffer());
    const frames = Math.max(1, Math.ceil(decoded.duration * SAMPLE_RATE));
    const Off = window.OfflineAudioContext || window.webkitOfflineAudioContext;
    const off = new Off(1, frames, SAMPLE_RATE);
    const src = off.createBufferSource();
    src.buffer = decoded;
    src.connect(off.destination);
    src.start();
    const rendered = await off.startRendering();
    return { wav: codificarWav(rendered.getChannelData(0)), duracionMs: Math.round(decoded.duration * 1000) };
  } finally {
    ctx.close?.();
  }
}

/**
 * Empieza a grabar. Devuelve { resultado, detener, cancelar }.
 * resultado → { wav, duracionMs } o null si se canceló / no se oyó voz.
 */
export async function iniciarGrabacion({ maxMs = 45000, silencioMs = 1500, sinVozMs = 8000, onNivel } = {}) {
  const stream = await navigator.mediaDevices.getUserMedia({
    audio: { echoCancellation: true, noiseSuppression: true },
  });
  const mime = MIMES.find((m) => MediaRecorder.isTypeSupported?.(m));
  const rec = new MediaRecorder(stream, mime ? { mimeType: mime } : undefined);
  const partes = [];
  let cancelado = false;
  let oyoVoz = false;

  const AC = window.AudioContext || window.webkitAudioContext;
  const ctxNivel = new AC();
  const analizador = ctxNivel.createAnalyser();
  analizador.fftSize = 512;
  ctxNivel.createMediaStreamSource(stream).connect(analizador);
  const datos = new Uint8Array(analizador.fftSize);

  const inicio = performance.now();
  let ultimaVoz = inicio;
  let timer = null;

  function liberar() {
    clearInterval(timer);
    stream.getTracks().forEach((t) => t.stop()); // apaga el micrófono
    ctxNivel.close?.();
    onNivel?.(0);
  }

  const resultado = new Promise((resolve, reject) => {
    rec.ondataavailable = (e) => e.data?.size && partes.push(e.data);
    rec.onerror = () => {
      liberar();
      reject(new Error("No pude grabar el audio."));
    };
    rec.onstop = async () => {
      liberar();
      if (cancelado || !oyoVoz) return resolve(null);
      try {
        resolve(await aWav16k(new Blob(partes, { type: rec.mimeType || mime || "audio/webm" })));
      } catch {
        reject(new Error("No pude procesar el audio de este dispositivo."));
      } finally {
        partes.length = 0; // soltar el audio de memoria
      }
    };
  });

  function detener() {
    if (rec.state !== "inactive") rec.stop();
  }

  timer = setInterval(() => {
    analizador.getByteTimeDomainData(datos);
    let suma = 0;
    for (const d of datos) suma += ((d - 128) / 128) ** 2;
    const nivel = Math.sqrt(suma / datos.length);
    onNivel?.(Math.min(1, nivel * 6));
    const ahora = performance.now();
    if (nivel > UMBRAL_VOZ) {
      oyoVoz = true;
      ultimaVoz = ahora;
    }
    if (ahora - inicio > maxMs) detener();
    else if (oyoVoz && ahora - ultimaVoz > silencioMs) detener();
    else if (!oyoVoz && ahora - inicio > sinVozMs) detener();
  }, 80);

  rec.start();
  return {
    resultado,
    detener,
    cancelar() {
      cancelado = true;
      detener();
    },
  };
}
