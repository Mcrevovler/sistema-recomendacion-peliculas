"use strict";
const $ = (id) => document.getElementById(id);
const ORDEN = [["accion", "a"], ["ciencia_ficcion", "c"], ["tolera_terror", "t"], ["mayor_edad", "m"]];
const prefs = { accion: false, ciencia_ficcion: false, tolera_terror: false, mayor_edad: false };
let catalogo = null;     // /api/catalogo
let ultimo = null;       // última respuesta de /api/recomendar
let referencia = null;   // /api/algebra-booleana (identidades, propiedades)
let peticion = 0;
let referenciaPintada = false;

const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const vf = (b) => `<span class="${b ? "v" : "f"}">${b ? "V" : "F"}</span>`;
const valores = () => Object.fromEntries(ORDEN.map(([campo, letra]) => [letra, prefs[campo]]));

async function pedir(url, opciones) {
  const r = await fetch(url, opciones);
  const datos = await r.json();
  if (!r.ok) throw new Error(datos.error || "Error del servidor");
  return datos;
}
function mostrarError(msg) {
  const el = $("aviso-error");
  el.textContent = msg || "";
  el.hidden = !msg;
}
function tabla(columnas, filas, clase = "centrada") {
  const cab = columnas.map((c) => `<th>${esc(c)}</th>`).join("");
  const cuerpo = filas.map((f) => `<tr>${f.map((v) => `<td>${typeof v === "boolean" ? vf(v) : esc(v)}</td>`).join("")}</tr>`).join("");
  return `<table class="tabla ${clase}"><thead><tr>${cab}</tr></thead><tbody>${cuerpo}</tbody></table>`;
}
function tablaPasos(pasos) {
  const filas = pasos.map((p, i) => `<tr><td>${i + 1}</td><td class="mono">${esc(p.expresion)}</td><td class="mono">${esc(p.sustituida)}</td><td>${vf(p.valor)}</td></tr>`).join("");
  return `<div class="scroll"><table class="tabla"><thead><tr><th>Paso</th><th>Subexpresión</th><th>Con tus valores</th><th>Resultado</th></tr></thead><tbody>${filas}</tbody></table></div>`;
}

/* ---------- Navegación ---------- */
document.querySelectorAll(".menu button").forEach((b) => b.addEventListener("click", () => irA(b.dataset.vista)));
function irA(vista) {
  document.querySelectorAll(".menu button").forEach((x) => {
    if (x.dataset.vista === vista) x.setAttribute("aria-current", "page"); else x.removeAttribute("aria-current");
  });
  document.querySelectorAll(".vista").forEach((s) => (s.hidden = s.id !== `vista-${vista}`));
  if (vista === "referencia") cargarReferencia();
  window.scrollTo({ top: 0 });
}

/* ---------- Preferencias y recomendación ---------- */
document.querySelectorAll(".pref").forEach((b) =>
  b.addEventListener("click", () => {
    const campo = b.dataset.campo;
    prefs[campo] = !prefs[campo];
    b.setAttribute("aria-checked", prefs[campo]);
    b.querySelector(".estado").textContent = prefs[campo] ? "V" : "F";
    recomendar();
  })
);

async function recomendar() {
  const mia = ++peticion;
  try {
    const d = await pedir("/api/recomendar", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(prefs) });
    if (mia !== peticion) return;
    ultimo = d;
    mostrarError("");
    pintarResultado();
    pintarCatalogo();
  } catch (e) { mostrarError(e.message); }
}

function indiceCatalogo(nombre) {
  return catalogo ? catalogo.peliculas.findIndex((p) => p.nombre === nombre) : 0;
}

function pintarResultado() {
  const v = valores();
  $("valoracion").innerHTML = Object.entries(v).map(([k, b]) => `${k} = <span class="${b ? "v" : "f"}">${b ? "V" : "F"}</span>`).join(" &nbsp; ");
  const si = ultimo.recomendadas, no = ultimo.no_recomendadas;
  $("conteo").textContent = `${si.length} de ${si.length + no.length} películas cumplen su regla`;
  const tarjetas = [...si.map((p) => [p, true]), ...no.map((p) => [p, false])];
  $("rejilla").innerHTML = tarjetas.map(([p, cumple], i) => {
    const idx = indiceCatalogo(p.nombre);
    return `<li><button class="poster ${cumple ? "si" : "no"}" style="--h:${(idx * 47) % 360};--i:${i}" data-nombre="${esc(p.nombre)}" aria-label="${esc(p.nombre)}: ${cumple ? "se recomienda" : "no se recomienda"}. Ver por qué">
      <span class="poster-arte"><span class="sello">${cumple ? "SE RECOMIENDA" : "NO CUMPLE"}</span><span class="inicial" aria-hidden="true">${esc(p.nombre[0])}</span></span>
      <span class="poster-cuerpo">
        <h3>${esc(p.nombre)}</h3>
        <p class="regla">${esc(p.formula)}</p>
        <p class="calculo">${esc(p.sustitucion)} = <b>${cumple ? "V" : "F"}</b></p>
        <span class="ver">Ver por qué →</span>
      </span></button></li>`;
  }).join("");
  $("rejilla").querySelectorAll(".poster").forEach((b) => b.addEventListener("click", () => abrirDetalle(b.dataset.nombre, "logica")));

  const todas = [...si, ...no];
  const coinciden = todas.filter((p) => p.coinciden).length;
  const c = $("comprobacion");
  c.className = "comprobacion" + (coinciden === todas.length ? "" : " mal");
  c.textContent = coinciden === todas.length
    ? `Comprobación con tus valores: las ${todas.length} reglas dan el mismo resultado en lógica proposicional y en el anillo booleano.`
    : `Atención: ${todas.length - coinciden} regla(s) no coinciden entre lógica y anillo booleano.`;
}

/* ---------- Catálogo ---------- */
function pintarCatalogo() {
  if (!ultimo) return;
  const todas = [...ultimo.recomendadas, ...ultimo.no_recomendadas].sort((x, y) => indiceCatalogo(x.nombre) - indiceCatalogo(y.nombre));
  const cuerpo = document.querySelector("#tabla-catalogo tbody");
  cuerpo.innerHTML = todas.map((p) => `<tr tabindex="0" data-nombre="${esc(p.nombre)}"><td><b>${esc(p.nombre)}</b></td><td class="mono">${esc(p.formula)}</td><td class="mono">${esc(p.anillo.expresion)}</td><td class="mono">${esc(p.anillo.polinomio)}</td></tr>`).join("");
  document.getElementById("tabla-catalogo").classList.add("click");
  cuerpo.querySelectorAll("tr").forEach((tr) => {
    tr.addEventListener("click", () => abrirDetalle(tr.dataset.nombre, "algebra"));
    tr.addEventListener("keydown", (e) => { if (e.key === "Enter") abrirDetalle(tr.dataset.nombre, "algebra"); });
  });
  const grupos = {};
  todas.forEach((p) => (grupos[p.formula] = [...(grupos[p.formula] || []), p.nombre]));
  const repetidas = Object.entries(grupos).filter(([, n]) => n.length > 1);
  $("nota-repetidas").textContent = repetidas.map(([f, n]) => `${n.join(" y ")} comparten la misma regla (${f}), por eso siempre se recomiendan juntas.`).join(" ");
}

/* ---------- Referencia ---------- */
async function cargarReferencia() {
  try {
    if (!referenciaPintada) {
      const [tablas, alg] = await Promise.all([pedir("/api/tablas-verdad"), pedir("/api/algebra-booleana")]);
      referencia = alg;
      referenciaPintada = true;
      $("tablas-verdad").innerHTML = tablas.map((t) => `<div class="tarjeta"><h4>${esc(t.nombre)}</h4>${tabla(t.columnas, t.filas)}</div>`).join("");
      $("tablas-anillo").innerHTML = alg.tablas.map((t) => `<div class="tarjeta"><h4>${esc(t.nombre)}</h4>${tabla(t.columnas, t.filas)}</div>`).join("");
      $("tabla-propiedades").querySelector("tbody").innerHTML = alg.propiedades.map((p) => `<tr><td>${esc(p.nombre)}</td><td class="mono">${esc(p.enunciado)}</td><td>${p.casos}</td><td>${vf(p.cumple)}</td></tr>`).join("");
    }
    const todas = ultimo ? [...ultimo.recomendadas, ...ultimo.no_recomendadas] : [];
    $("tabla-identidades").querySelector("tbody").innerHTML = referencia.identidades.map((i) => {
      const usan = todas.filter((p) => p.anillo.identidades.includes(i.nombre)).map((p) => `<span class="etiqueta">${esc(p.nombre)}</span>`).join("") || "—";
      return `<tr><td>${esc(i.nombre)}</td><td class="mono">${esc(i.enunciado)}</td><td>${i.casos}</td><td>${vf(i.cumple)}</td><td>${usan}</td></tr>`;
    }).join("");
  } catch (e) { mostrarError(e.message); }
}

/* ---------- Detalle de una película ---------- */
const dialogo = $("dialogo");
let actual = null;
let pestana = "logica";

async function abrirDetalle(nombre, tab) {
  actual = [...ultimo.recomendadas, ...ultimo.no_recomendadas].find((p) => p.nombre === nombre);
  if (!referencia) {
    try { referencia = await pedir("/api/algebra-booleana"); } catch (e) { mostrarError(e.message); return; }
  }
  $("dialogo-titulo").textContent = actual.nombre;
  const ins = $("dialogo-estado");
  ins.className = "insignia " + (actual.se_recomienda ? "si" : "no");
  ins.textContent = actual.se_recomienda ? "SE RECOMIENDA" : "NO SE RECOMIENDA";
  if (!dialogo.open) dialogo.showModal();
  mostrarPestana(tab);
}

document.querySelectorAll(".subpestanas button").forEach((b) => b.addEventListener("click", () => mostrarPestana(b.dataset.tab)));
$("cerrar").addEventListener("click", () => dialogo.close());
dialogo.addEventListener("click", (e) => { if (e.target === dialogo) dialogo.close(); });

async function mostrarPestana(tab) {
  pestana = tab;
  document.querySelectorAll(".subpestanas button").forEach((b) => b.setAttribute("aria-selected", b.dataset.tab === tab));
  const cuerpo = $("dialogo-cuerpo");
  cuerpo.scrollTop = 0;
  if (tab === "logica") cuerpo.innerHTML = htmlLogica(actual);
  if (tab === "algebra") cuerpo.innerHTML = htmlAlgebra(actual);
  if (tab === "tabla") {
    cuerpo.innerHTML = '<p class="nota">Cargando…</p>';
    try {
      const d = await pedir(`/api/peliculas/${encodeURIComponent(actual.nombre)}/tabla-verdad`);
      if (pestana === "tabla") cuerpo.innerHTML = htmlTabla(d);
    } catch (e) { cuerpo.innerHTML = `<p class="error">${esc(e.message)}</p>`; }
  }
  cuerpo.querySelectorAll("[data-ir]").forEach((b) => b.addEventListener("click", () => { dialogo.close(); irA(b.dataset.ir); }));
}

function htmlLogica(p) {
  return `
    <div class="bloque"><h4>Regla del catálogo</h4><code class="formula grande">${esc(p.formula)}</code>
      <p class="nota">Es la regla de <code>CATALOGO["${esc(p.nombre)}"]</code> escrita con ∧ (y), ∨ (o) y ¬ (no).</p></div>
    <div class="bloque"><h4>Con tus preferencias</h4><code class="formula">${esc(p.sustitucion)}</code></div>
    <div class="bloque"><h4>Evaluación paso a paso</h4>${p.pasos_logica.length ? tablaPasos(p.pasos_logica) : '<p class="nota">La regla es una sola proposición: toma directamente el valor de la preferencia.</p>'}</div>
    <div class="igualdad"><b>Resultado</b> ${vf(p.se_recomienda)} → ${p.se_recomienda ? "la película se recomienda" : "la película no se recomienda"}</div>
    <p class="nota">Siguiente: la pestaña «Álgebra de Boole» muestra la misma regla en el anillo booleano.</p>`;
}

function htmlAlgebra(p) {
  const a = p.anillo;
  const ident = a.identidades.map((n) => referencia.identidades.find((i) => i.nombre === n)).filter(Boolean);
  const listaIdent = ident.length
    ? ident.map((i) => `<p style="margin:6px 0"><span class="etiqueta">${esc(i.nombre)}</span><code>${esc(i.enunciado)}</code> ${vf(i.cumple)}</p>`).join("")
    : '<p class="nota">La regla es una sola proposición, no necesita traducción.</p>';
  const soloProducto = ident.length === 1 && ident[0].nombre === "Conjunción";
  return `
    <div class="bloque"><h4>1. De la lógica al anillo booleano</h4>
      <p class="nota">En el anillo ({F, V}, △, ∧) la suma es la diferencia simétrica y el producto es la conjunción. Cada operador lógico se reescribe con una identidad verificada en todos los casos:</p>
      ${listaIdent}
      ${soloProducto ? '<p class="nota">La conjunción ya es el producto del anillo: la regla no cambia de forma.</p>' : ""}
      <p class="nota" style="margin-bottom:2px">Regla lógica</p><code class="formula">${esc(p.formula)}</code>
      <p class="nota" style="margin-bottom:2px">Misma regla en el anillo</p><code class="formula grande">${esc(a.expresion)}</code></div>
    <div class="bloque"><h4>2. Evaluación con tus valores</h4><code class="formula">${esc(a.sustitucion)}</code>
      ${a.pasos.length ? tablaPasos(a.pasos) : '<p class="nota">Solo hay una proposición: toma su valor directamente.</p>'}</div>
    <div class="bloque"><h4>3. Forma polinómica</h4><code class="formula grande">${esc(a.polinomio)}</code>
      <p class="nota">Suma (△) de productos (∧): la forma normal de la regla en el anillo booleano, calculada a partir de su tabla de verdad. La suma del anillo es conmutativa y asociativa, F es su neutro y cada elemento es su propio inverso; el producto es asociativo, idempotente y distribuye sobre △. Esas propiedades están verificadas en la <button class="enlace" data-ir="referencia">referencia matemática</button>.</p></div>
    <div class="igualdad ${p.coinciden ? "" : "mal"}"><b>Resultado</b> Lógica ${vf(p.se_recomienda)} · Anillo ${vf(p.coinciden ? p.se_recomienda : !p.se_recomienda)} ${p.coinciden ? "· coinciden ✓" : "· NO coinciden"}</div>`;
}

function indiceFila() {
  const v = valores();
  return (v.a ? 8 : 0) + (v.c ? 4 : 0) + (v.t ? 2 : 0) + (v.m ? 1 : 0);
}
function htmlTabla(d) {
  const actualIdx = indiceFila();
  const filas = d.filas.map((f, i) => `<tr class="${i === actualIdx ? "actual" : ""}">${f.slice(0, 4).map(vf).map((x) => `<td>${x}</td>`).join("")}<td>${vf(f[4])}</td><td>${vf(d.resultado_anillo[i])}</td></tr>`).join("");
  return `
    <div class="bloque"><h4>Regla</h4><code class="formula grande">${esc(d.formula)}</code>
    <p class="nota">Las 16 combinaciones posibles de a, c, t, m. La columna «Lógica» sale de la regla del catálogo y la columna «Anillo» de su traducción con △ y ∧: son idénticas. La fila resaltada es tu combinación actual.</p></div>
    <div class="scroll"><table class="tabla centrada"><thead><tr><th>a</th><th>c</th><th>t</th><th>m</th><th>Lógica</th><th>Anillo</th></tr></thead><tbody>${filas}</tbody></table></div>`;
}

/* ---------- Inicio ---------- */
(async function iniciar() {
  try {
    catalogo = await pedir("/api/catalogo");
    $("leyenda").textContent = Object.entries(catalogo.variables).map(([k, v]) => `${k} = ${v.toLowerCase()}`).join(" · ");
    await recomendar();
  } catch (e) { mostrarError(e.message); }
})();
