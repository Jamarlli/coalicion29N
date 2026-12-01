/* Coalición 29N. Secciones: qué harán (medidas comunes), qué negociarán (objetivos con medidas distintas y choques), por tema. Además: fichas, método, búsqueda. */
(function () {
  'use strict';

  const D = window.COINCIDENCIAS;
  const main = document.getElementById('main');
  if (!D || !Array.isArray(D.medidas)) {
    main.innerHTML = '<div class="fallo"><h1>No se han podido cargar los datos</h1><p>Falta el archivo de datos o está dañado. Recarga la página.</p></div>';
    return;
  }
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));
  // Escapa HTML y une con espacio duro «5 %», «20 %», «3,2 %» para que el signo no quede solo en otra línea
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])).replace(/(\d) (%|€)/g, '$1 $2');
  const norm = (s) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const fmt = (n) => n.toLocaleString('es-ES');
  const plural = (n, uno, varios) => (n === 1 ? uno : varios).replace('{n}', fmt(n));

  /* ---------- Índices ---------- */
  const [A, B] = D.par;
  const P = Object.fromEntries(D.partidos.map((p) => [p.id, p]));
  const PA = P[A];
  const PB = P[B];
  const sub = {};
  const BL = {};
  D.bloques.forEach((b) => { BL[b.id] = b; b.subtemas.forEach((s) => { sub[s.id] = s; }); });
  const EX = D.extractos;
  const OBJ = Object.fromEntries(D.objetivos.map((o) => [o.i, o]));
  const MED = Object.fromEntries(D.medidas.map((m) => [m.i, m]));
  const CHO = Object.fromEntries(D.choques.map((c) => [c.i, c]));
  const V = D.via || {};
  const COMUNES = D.medidas.filter((m) => m.q === 'ambos');
  const OBJ_COM = D.objetivos.filter((o) => o.e === 'comun');
  const OBJ_DISTINTOS = OBJ_COM.filter((o) => !o.c);
  const NEGOCIAR = new Set(OBJ_DISTINTOS.map((o) => o.i));
  const elPartido = (p) => (p.corto === 'PP' ? 'el PP' : p.corto);
  const bloqueDeM = (m) => OBJ[m.o].b;
  const porBloque = (lista, f) => D.bloques.map((b) => ({ b, xs: lista.filter((x) => f(x) === b.id) })).filter((g) => g.xs.length);

  const VER = {
    via_libre: { n: 'Vía libre', d: 'PP y Vox pueden aprobarla con su mayoría y no hemos encontrado obstáculos jurídicos relevantes.', s: 3 },
    condiciones: { n: 'Con condiciones', d: 'Se puede, pero depende de cómo se diseñe, de las comunidades autónomas, de Bruselas o del dinero.', s: 2 },
    dificil: { n: 'Difícil', d: 'Choca con una norma superior o con la jurisprudencia, o depende de actores que PP y Vox no controlan.', s: 1 },
    bloqueada: { n: 'Bloqueada', d: 'No se puede sin reformar la Constitución, para lo que no tienen mayoría, o sin cambiar el derecho europeo.', s: 0 },
    vaga: { n: 'Sin concretar', d: 'Los programas no la concretan lo bastante para evaluarla.', s: -1 },
  };
  const ORDEN_VER = ['via_libre', 'condiciones', 'dificil', 'bloqueada', 'vaga'];
  const MAY = {
    gobierno: 'Basta con el Gobierno (reglamento o decisión)', simple: 'Mayoría simple de las Cortes', absoluta: 'Mayoría absoluta del Congreso (176)',
    tres_quintos: 'Tres quintos de cada cámara (210 en el Congreso)', dos_tercios: 'Dos tercios de cada cámara (reforma constitucional)',
    otros: 'Depende de otros actores', no_aplica: '',
  };
  const OBS = {
    rango: 'Tipo de norma', constitucion: 'Constitución', ue: 'Derecho de la UE', cedh: 'Convenio Europeo de Derechos Humanos',
    competencias: 'Competencias autonómicas', coste: 'Coste y reglas fiscales', tratados: 'Tratados internacionales', practico: 'Obstáculos prácticos',
  };
  const NIV = { bloquea: 'Lo impide', alto: 'Grave', medio: 'Moderado', bajo: 'Leve' };
  const CONF = { alta: 'Confianza alta', media: 'Confianza media', baja: 'Confianza baja' };
  const verDe = (id) => (V[id] ? V[id].ver : null);
  const cuentaVer = (lista) => Object.fromEntries(ORDEN_VER.map((k) => [k, lista.filter((x) => verDe(x.i) === k).length]));

  /* ---------- Piezas ---------- */
  const ICO = {
    chev: '<svg class="i i-chev" viewBox="0 0 16 16" aria-hidden="true"><path d="m4 6 4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    ext: '<svg class="i" viewBox="0 0 16 16" aria-hidden="true"><path d="M6.5 3.5h-3v9h9v-3M9.5 3h3.5v3.5M13 3 7.5 8.5" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    der: '<svg class="i" viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    izq: '<svg class="i" viewBox="0 0 16 16" aria-hidden="true"><path d="M13 8H3M7 4 3 8l4 4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    si: '<svg class="i" viewBox="0 0 16 16" aria-hidden="true"><path d="m3.5 8.5 3 3 6-7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    no: '<svg class="i" viewBox="0 0 16 16" aria-hidden="true"><path d="m4.5 4.5 7 7m0-7-7 7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
  };
  const punto = (p) => `<span class="pc" data-p="${p.id}" aria-hidden="true"></span>`;
  const enlacePDF = (id) => `${P[EX[id].p].fuente}#page=${EX[id].g}`;
  const enlaceP29 = (id) => `${D.origen.url}#/e/${id}`;
  const hrefTema = (b) => `#/tema/${b.id}`;

  const barras = (k) => (VER[k].s < 0 ? '' : `<span class="vb-s" aria-hidden="true">${[1, 2, 3].map((n) => `<i${n <= VER[k].s ? ' class="on"' : ''}></i>`).join('')}</span>`);
  function chipVer(k, pequeno) {
    return `<span class="vb vb--${k}${pequeno ? ' vb--p' : ''}" title="${esc(VER[k].d)}">${barras(k)}${VER[k].n}</span>`;
  }
  function chip(id, pequeno) {
    const k = verDe(id);
    return k ? chipVer(k, pequeno) : `<span class="vb vb--sin${pequeno ? ' vb--p' : ''}">Sin evaluar</span>`;
  }
  const comunBadge = (m) => `<span class="gr gr--${m.g === 'igual' ? 'igual' : 'parecida'}">${m.g === 'igual' ? 'Los dos, igual' : 'Los dos, con matices'}</span>`;

  function fuente(id) {
    const e = EX[id];
    const s = [];
    if (e.g) s.push(`<a href="${esc(enlacePDF(id))}" target="_blank" rel="noopener">PDF, p. ${e.g}${ICO.ext}</a>`);
    s.push(`<a href="${esc(enlaceP29(id))}" target="_blank" rel="noopener">Ver en Programas 29N${ICO.ext}</a>`);
    return `<p class="src">${s.join('')}</p>`;
  }
  const entero = (id, cita) => `<details class="ent" data-cita="${esc(cita)}"><summary>Leer el extracto entero${ICO.chev}</summary>
    <div class="ex-txt">${EX[id].c}</div></details>`;
  const citasDe = (citas) => citas.map(([id, cita]) => `<div class="cq"><blockquote class="cita">${esc(cita)}</blockquote>${fuente(id)}${entero(id, cita)}</div>`).join('');

  function lado(p, citas, vacio) {
    return `<section class="lado" data-p="${p.id}" aria-label="${esc(p.corto)}">
      <h4 class="lado-h">${punto(p)}${esc(p.corto)}</h4>
      ${citas.length ? citasDe(citas) : `<p class="vacio">${vacio || 'Su programa no dice nada.'}</p>`}
    </section>`;
  }
  const par = (x) => `<div class="ac-par">${lado(PA, x.a)}${lado(PB, x.b)}</div>`;

  function panelVia(id) {
    const v = V[id];
    if (!v) return '<div class="via"><p class="vacio">Aún no hemos evaluado su viabilidad.</p></div>';
    const n = Object.fromEntries(v.fu.map((f, k) => [f.i, k + 1]));
    const refs = (fs) => fs.map((f) => `<a class="ref" href="#ref-${esc(id)}-${n[f]}" data-salto="ref-${esc(id)}-${n[f]}">${n[f]}</a>`).join('');
    const may = MAY[v.may];
    return `<div class="via">
      <div class="via-cab">${chip(id)}<span class="via-conf">${CONF[v.conf] || ''}</span></div>
      <p class="via-res">${esc(v.res)}</p>
      <dl class="via-dl">
        ${v.via ? `<div><dt>Qué haría falta</dt><dd>${esc(v.via)}</dd></div>` : ''}
        ${may ? `<div><dt>Mayoría</dt><dd>${esc(may)}${v.may === 'otros' ? '' : ` <span class="al al--${v.al ? 'si' : 'no'}">${v.al ? ICO.si + 'PP y Vox la tienen' : ICO.no + 'PP y Vox no la tienen'}</span>`}</dd></div>` : ''}
        ${v.est ? `<div><dt>Situación actual</dt><dd>${esc(v.est)}</dd></div>` : ''}
      </dl>
      ${v.obs.length ? `<h5 class="via-h">Obstáculos</h5><ul class="obs">${v.obs.map((o) => `<li class="obs-i obs--${o.n}">
          <span class="obs-n">${NIV[o.n]}</span><div><span class="obs-t">${esc(OBS[o.t] || o.t)}</span> ${esc(o.x)} ${refs(o.f)}</div></li>`).join('')}</ul>`
        : '<p class="via-nada">No hemos encontrado obstáculos jurídicos relevantes.</p>'}
      <details class="ent fu-w"><summary>Fuentes (${v.fu.length})${ICO.chev}</summary>
      <ol class="fu">${v.fu.map((f, k) => `<li id="ref-${esc(id)}-${k + 1}"><a href="${esc(f.u)}" target="_blank" rel="noopener">${esc(f.t)}${ICO.ext}</a><span class="fu-d">${esc(f.d)}</span></li>`).join('')}</ol></details>
    </div>`;
  }

  // Una medida común: fila que se despliega con el matiz, las citas y la viabilidad
  function filaComun(m, o = {}) {
    const ob = OBJ[m.o];
    return `<li class="fm" id="${o.ancla === false ? '' : m.i}"><details${o.abierta ? ' open' : ''}><summary>
        <span class="fm-t"><span class="fm-n">${esc(m.t)}</span>${o.sinObj ? '' : `<span class="fm-o">${esc(ob.t)}</span>`}</span>
        <span class="fm-v">${chip(m.i)}</span>${ICO.chev}</summary>
      <div class="fm-b">
        ${m.z ? `<p class="ac-m"><strong>Matiz:</strong> ${esc(m.z)}</p>` : ''}
        ${par(m)}
        <h4 class="fm-h">¿Se puede hacer?</h4>
        ${panelVia(m.i)}
        <p class="fm-l"><a href="#/m/${m.i}">Enlace a esta medida</a> · <a href="#/o/${ob.i}">Objetivo: ${esc(ob.t)}</a></p>
      </div></details></li>`;
  }

  // Medida de un solo partido: fila compacta con su cita
  function filaSola(m) {
    const p = m.q === 'a' ? PA : PB;
    const citas = m.q === 'a' ? m.a : m.b;
    return `<li class="fs" id="${m.i}"><details><summary>${punto(p)}<span class="fs-t">${esc(m.t)}</span>${ICO.chev}</summary>
      <div class="fs-b">${citasDe(citas)}</div></details></li>`;
  }

  function tarjetaObjetivo(o, opc = {}) {
    const meds = o.m.map((i) => MED[i]);
    const com = meds.filter((m) => m.q === 'ambos');
    const sa = meds.filter((m) => m.q === 'a');
    const sb = meds.filter((m) => m.q === 'b');
    const h = opc.h || 'h3';
    const etiqueta = o.e === 'comun' ? (o.c ? '<span class="gr gr--igual">Objetivo común</span>' : '<span class="gr gr--parecida">Objetivo común, medidas distintas</span>')
      : `<span class="gr gr--solo">${punto(o.e === 'solo_a' ? PA : PB)}Solo ${esc((o.e === 'solo_a' ? PA : PB).corto)}</span>`;
    const columna = (p, xs, decl) => `<div class="oc" data-p="${p.id}"><h4 class="lado-h">${punto(p)}${esc(p.corto)} propone<span class="c">${xs.length}</span></h4>
      ${xs.length ? `<ul class="fss">${xs.map(filaSola).join('')}</ul>` : ''}
      ${decl.length ? `<div class="decl"><p class="decl-h">${xs.length ? 'Además, declara el objetivo:' : 'Declara el objetivo, sin medida concreta:'}</p>${citasDe(decl)}</div>` : ''}
      ${!xs.length && !decl.length ? `<p class="vacio">${com.length ? 'Nada más que las medidas comunes.' : 'Nada.'}</p>` : ''}</div>`;
    const choques = D.choques.filter((c) => c.o === o.i);
    return `<article class="ob" id="${opc.ancla === false ? '' : o.i}">
      ${opc.limpia ? '' : `<div class="ac-cab">${etiqueta}<a class="ac-tema" href="${hrefTema(BL[o.b])}">${esc(BL[o.b].nombre)}</a></div>`}
      <${h} class="ac-t"><a href="#/o/${o.i}">${esc(o.t)}</a></${h}>
      ${com.length ? `<h4 class="ob-h">Lo proponen los dos<span class="c">${com.length}</span></h4><ul class="fms">${com.map((m) => filaComun(m, { sinObj: true, ancla: false })).join('')}</ul>` : ''}
      ${o.e === 'comun' && (sa.length || sb.length || o.d.a.length || o.d.b.length) && !(opc.limpia && !com.length) ? `<h4 class="ob-h">${com.length ? 'Y además, cada uno por su lado' : 'Cada uno por su lado'}</h4>` : ''}
      ${o.e === 'comun' ? `<div class="ob-dos">${columna(PA, sa, o.d.a)}${columna(PB, sb, o.d.b)}</div>`
        : `<ul class="fss">${(o.e === 'solo_a' ? sa : sb).map(filaSola).join('')}</ul>${(o.e === 'solo_a' ? o.d.a : o.d.b).length ? `<div class="decl">${citasDe(o.e === 'solo_a' ? o.d.a : o.d.b)}</div>` : ''}`}
      ${choques.length ? `<h4 class="ob-h ob-h--choque">Chocan en</h4><ul class="lista-t lista-t--choque">${choques.map((c) => `<li><a href="#/x/${c.i}">${esc(c.t)}</a></li>`).join('')}</ul>` : ''}
      ${o.e === 'comun' && V[o.i] ? `<details class="ob-via"${opc.abierta ? ' open' : ''}><summary><span>¿Es alcanzable el objetivo?</span>${chip(o.i, true)}${ICO.chev}</summary>${panelVia(o.i)}</details>` : ''}
    </article>`;
  }

  function tarjetaChoque(c, h = 'h3', limpia) {
    return `<article class="ac ac--choque" id="${c.i}">
      <div class="ac-cab"><span class="gr gr--choque">Chocan</span>${limpia ? '' : `<a class="ac-tema" href="${hrefTema(BL[c.k])}">${esc(BL[c.k].nombre)}</a>`}</div>
      <${h} class="ac-t"><a href="#/x/${c.i}">${esc(c.t)}</a></${h}>
      <p class="ac-m">${esc(c.z)}</p>
      ${par(c)}
      ${c.o ? `<p class="fm-l">Dentro del objetivo <a href="#/o/${c.o}">${esc(OBJ[c.o].t)}</a></p>` : ''}
    </article>`;
  }

  const seg = (clave, opciones, actual, etiqueta) => `<div class="seg" role="group" aria-label="${esc(etiqueta)}">${opciones.map(([v, t, n]) =>
    `<button type="button" data-${clave}="${v}" aria-pressed="${v === actual}">${t}${n != null ? `<span class="c">${fmt(n)}</span>` : ''}</button>`).join('')}</div>`;

  const indice = (grupos, pref) => `<ol class="lado-l" aria-label="Temas">${grupos.map(({ b, xs }) =>
    `<li><a href="#${pref}-${b.id}" data-salto="${pref}-${b.id}"><span>${esc(b.nombre)}</span><span class="c">${xs.length}</span></a></li>`).join('')}</ol>`;

  function agrupado(grupos, pref, pinta) {
    if (!grupos.length) return '<p class="vacio">No hay nada que mostrar con este filtro.</p>';
    return `<div class="con-lado">${indice(grupos, pref)}<div>${grupos.map(({ b, xs }) => `<section class="grupo" id="${pref}-${b.id}" aria-labelledby="${pref}h-${b.id}">
      <h2 id="${pref}h-${b.id}"><a href="${hrefTema(b)}">${esc(b.nombre)}</a><span class="c">${xs.length}</span></h2>
      ${pinta(xs)}</section>`).join('')}</div></div>`;
  }

  function escanos() {
    const c = D.escanos.congreso;
    return `<p class="esc-l"><strong>${fmt(c.coalicion)} de ${c.total} escaños.</strong> Pueden aprobar leyes y leyes orgánicas. No llegan a los 210 que hacen falta para reformar la Constitución o elegir el TC y el CGPJ.</p>`;
  }

  /* ---------- Vistas ---------- */
  function vInicio(filtro) {
    const f = ORDEN_VER.includes(filtro) ? filtro : 'todas';
    const n = cuentaVer(COMUNES);
    const lista = f === 'todas' ? COMUNES : COMUNES.filter((m) => verDe(m.i) === f);
    return `<div class="cab"><h1>Qué harán ${esc(PA.corto)} y ${esc(PB.corto)}</h1>
        <p class="lead">Las ${fmt(COMUNES.length)} medidas que proponen los dos, y si se pueden aprobar.</p>${escanos()}</div>
      <div class="barra" id="lista">${seg('ver', [['todas', 'Todas', COMUNES.length], ...ORDEN_VER.filter((k) => n[k]).map((k) => [k, barras(k) + VER[k].n, n[k]])], f, 'Viabilidad')}</div>
      ${f !== 'todas' ? `<p class="sec-d filtro-d">${esc(VER[f].d)}</p>` : ''}
      ${agrupado(porBloque(lista, bloqueDeM), 'c', (xs) => `<ul class="fms">${xs.map((m) => filaComun(m)).join('')}</ul>`)}`;
  }
  function vNegociaran(filtro) {
    const f = ['distintas', 'choques'].includes(filtro) ? filtro : 'todo';
    const xs = [...(f === 'distintas' ? [] : D.choques.map((c) => ({ b: c.k, h: () => tarjetaChoque(c, 'h3', true) }))),
      ...(f === 'choques' ? [] : OBJ_DISTINTOS.map((o) => ({ b: o.b, h: () => tarjetaObjetivo(o, { limpia: true }) })))];
    return `<div class="cab"><h1>Qué negociarán</h1>
        <p class="lead">Objetivos que comparten con medidas distintas, y asuntos en los que chocan.</p></div>
      <div class="barra" id="lista">${seg('neg', [['todo', 'Todo', D.choques.length + OBJ_DISTINTOS.length], ['distintas', 'Medidas distintas', OBJ_DISTINTOS.length],
        ['choques', '<span class="seg-x" aria-hidden="true">≠</span>Choques', D.choques.length]], f, 'Qué mostrar')}</div>
      ${agrupado(porBloque(xs, (x) => x.b), 'n', (ys) => `<div class="fichas">${ys.map((y) => y.h()).join('')}</div>`)}`;
  }
  function vTemas() {
    const filas = D.bloques.map((b) => ({ b,
      h: COMUNES.filter((m) => bloqueDeM(m) === b.id).length,
      n: OBJ_DISTINTOS.filter((o) => o.b === b.id).length,
      x: D.choques.filter((c) => c.k === b.id).length,
      s: D.medidas.filter((m) => m.q !== 'ambos' && bloqueDeM(m) === b.id).length,
    })).filter((f) => f.h + f.n + f.x + f.s);
    return `<div class="cab"><h1>Por tema</h1></div>
      <ul class="temas-l">${filas.map((f) => `<li><a href="${hrefTema(f.b)}"><span class="tl-n">${esc(f.b.nombre)}</span>
        <span class="tl-d">${[f.h && `${fmt(f.h)} harán`, f.n && `${fmt(f.n)} por negociar`, f.x && `<span class="tl-x">${plural(f.x, '{n} choque', '{n} choques')}</span>`].filter(Boolean).join(' · ')}</span>${ICO.der}</a></li>`).join('')}</ul>`;
  }
  function vTema(id) {
    const k = D.bloques.findIndex((b) => b.id === id);
    if (k < 0) return vNoExiste();
    const b = D.bloques[k];
    const com = COMUNES.filter((m) => bloqueDeM(m) === b.id);
    const neg = [...D.choques.filter((c) => c.k === b.id).map((c) => tarjetaChoque(c, 'h3', true)), ...OBJ_DISTINTOS.filter((o) => o.b === b.id).map((o) => tarjetaObjetivo(o, { limpia: true }))];
    // Medidas de un solo partido que no estén ya en una tarjeta de «Negociarán»
    const solo = (p) => D.medidas.filter((m) => m.q === (p.id === A ? 'a' : 'b') && bloqueDeM(m) === b.id && !NEGOCIAR.has(m.o));
    const sec = (t, n, cuerpo) => `<section class="sec"><div class="sec-h"><h2>${t}<span class="c">${fmt(n)}</span></h2></div>${cuerpo}</section>`;
    const con = D.bloques.filter((x) => D.objetivos.some((o) => o.b === x.id));
    const j = con.indexOf(b);
    const ant = con[j - 1];
    const sig = con[j + 1];
    return `<div class="cab"><nav class="migas" aria-label="Estás en"><a href="#/temas">Por tema</a></nav><h1>${esc(b.nombre)}</h1></div>
      ${com.length ? sec('Harán', com.length, `<ul class="fms">${com.map((m) => filaComun(m)).join('')}</ul>`) : ''}
      ${neg.length ? sec('Negociarán', neg.length, `<div class="fichas">${neg.join('')}</div>`) : ''}
      ${[PA, PB].map((p) => {
        const xs = solo(p);
        // Objetivos que solo declara este partido, sin ninguna medida concreta
        const lado = p.id === A ? 'a' : 'b';
        const decl = D.objetivos.filter((o) => o.e === (p.id === A ? 'solo_a' : 'solo_b') && !o.m.length && o.b === b.id);
        return xs.length || decl.length ? `<details class="sec solo-d"><summary><h2>${punto(p)}Solo lo propone ${esc(elPartido(p))}<span class="c">${fmt(xs.length + decl.length)}</span></h2>${ICO.chev}</summary>
        ${xs.length ? `<ul class="fss">${xs.map(filaSola).join('')}</ul>` : ''}
        ${decl.length ? `<div class="sin-m"><p class="decl-h">Objetivo sin medida concreta</p>${decl.map((o) => `<div class="sin-m-o" id="${o.i}"><p class="sin-m-t"><a href="#/o/${o.i}">${esc(o.t)}</a></p>${citasDe(o.d[lado])}</div>`).join('')}</div>` : ''}
        </details>` : '';
      }).join('')}
      <nav class="pasos" aria-label="Otros temas">
        ${ant ? `<a href="${hrefTema(ant)}"><span class="k">${ICO.izq} Anterior</span><span class="n">${esc(ant.nombre)}</span></a>` : '<span></span>'}
        ${sig ? `<a class="der" href="${hrefTema(sig)}"><span class="k">Siguiente ${ICO.der}</span><span class="n">${esc(sig.nombre)}</span></a>` : ''}
      </nav>`;
  }
  function vMedida(id) {
    const m = MED[id];
    if (!m) return vNoExiste();
    const o = OBJ[m.o];
    if (m.q !== 'ambos') return vObjetivo(o.i, m.i);
    const otras = o.m.filter((i) => i !== id).map((i) => MED[i]);
    return `<div class="cab"><nav class="migas" aria-label="Estás en"><a href="#/">Qué harán</a><span aria-hidden="true">›</span><a href="${hrefTema(BL[o.b])}">${esc(BL[o.b].nombre)}</a></nav></div>
      <article class="ac ac--m"><div class="ac-cab">${comunBadge(m)}${chip(m.i)}</div>
        <h1 class="ac-t">${esc(m.t)}</h1>
        <p class="ac-o">Objetivo: <a href="#/o/${o.i}">${esc(o.t)}</a></p>
        ${m.z ? `<p class="ac-m"><strong>Matiz:</strong> ${esc(m.z)}</p>` : ''}
        ${par(m)}
        <h2 class="fm-h">¿Se puede hacer?</h2>
        ${panelVia(m.i)}
      </article>
      ${otras.length ? `<section class="sec"><div class="sec-h"><h2>Más medidas para «${esc(o.t)}»</h2><a class="mas" href="#/o/${o.i}">El objetivo entero ${ICO.der}</a></div>
        <ul class="fms">${otras.filter((x) => x.q === 'ambos').map((x) => filaComun(x, { sinObj: true, ancla: false })).join('')}</ul>
        <ul class="fss">${otras.filter((x) => x.q !== 'ambos').map(filaSola).join('')}</ul></section>` : ''}`;
  }

  function vObjetivo(id, abrir) {
    const o = OBJ[id];
    if (!o) return vNoExiste();
    setTimeout(() => {
      if (!abrir) return;
      const el = document.getElementById(abrir);
      if (el) { const d = $('details', el); if (d) d.open = true; el.scrollIntoView(); }
    });
    return `<div class="cab"><nav class="migas" aria-label="Estás en"><a href="#/temas">Por tema</a><span aria-hidden="true">›</span><a href="${hrefTema(BL[o.b])}">${esc(BL[o.b].nombre)}</a></nav></div>
      <div class="fichas">${tarjetaObjetivo(o, { h: 'h1', abierta: true, ancla: false })}</div>`;
  }

  function vChoque(id) {
    const c = CHO[id];
    if (!c) return vNoExiste();
    return `<div class="cab"><nav class="migas" aria-label="Estás en"><a href="#/negociaran">Qué negociarán</a><span aria-hidden="true">›</span><a href="${hrefTema(BL[c.k])}">${esc(BL[c.k].nombre)}</a></nav></div>
      <div class="fichas">${tarjetaChoque(c, 'h1')}</div>`;
  }

  function vMetodo() {
    const o = D.origen;
    const E = D.escanos;
    const nEx = (p) => Object.values(EX).filter((e) => e.p === p).length;
    const nFu = new Set(Object.values(V).flatMap((v) => v.fu.map((f) => f.u))).size;
    return `<div class="cab"><h1>Cómo se hizo</h1></div>
      <div class="prosa">
        <p>Esta web parte de <a href="${esc(o.url)}" target="_blank" rel="noopener">Programas 29N</a>, que trocea cada programa electoral del 29N en extractos literales, con su página del PDF oficial${o.commit ? ` (versión <code>${esc(o.commit)}</code>)` : ''}. De ahí salen todos los extractos del ${esc(PA.corto)} y de ${esc(PB.corto)}, sin tocar una coma. Aquí se citan ${fmt(nEx(A))} y ${fmt(nEx(B))}, respectivamente.</p>
        <h2>Objetivos y medidas</h2>
        <p>Que dos partidos hablen de lo mismo no dice qué harán. Por eso separamos dos cosas:</p>
        <ul>
          <li><strong>Objetivo:</strong> lo que el partido dice perseguir, sin fijar cómo. Por ejemplo, «Combatir la corrupción».</li>
          <li><strong>Medida:</strong> una acción concreta, cuyo cumplimiento se puede comprobar. Por ejemplo, «Derogar la Ley de Vivienda».</li>
        </ul>
        <p>Una medida es de los dos cuando, si el Gobierno la aplica tal como la describe uno, cumple también lo que promete el otro. Si va en la misma dirección pero con distinto alcance, explicamos la diferencia en la línea <strong>Matiz</strong> de la medida. Si cada uno propone un instrumento distinto para el mismo fin, son dos medidas distintas dentro de un <strong>objetivo común</strong>.</p>
        <p>Un modelo de IA (Claude) leyó todos los extractos de los dos programas siguiendo unas instrucciones escritas (<code>data/pares/INSTRUCCIONES.md</code> en el código). Un script comprueba que cada cita aparece tal cual en su extracto y que ningún extracto se queda sin revisar.</p>
        <h2>Viabilidad</h2>
        <p>Para cada medida común y cada objetivo común, otro modelo de IA buscó qué haría falta para llevarlo a cabo y qué lo podría impedir. Revisó:</p>
        <ul>
          <li>la mayoría necesaria;</li>
          <li>la Constitución y la jurisprudencia del Tribunal Constitucional;</li>
          <li>el derecho de la Unión Europea y el Convenio Europeo de Derechos Humanos;</li>
          <li>las competencias de las comunidades autónomas;</li>
          <li>el coste;</li>
          <li>los tratados internacionales.</li>
        </ul>
        <p>Cada obstáculo cita su fuente, preferentemente primaria: BOE, EUR-Lex, Tribunal Constitucional, TJUE, TEDH u organismos oficiales. En total hay ${fmt(nFu)} fuentes distintas. Una segunda revisión independiente comprobó las fuentes y las afirmaciones. Las instrucciones están en <code>data/viabilidad/</code>.</p>
        <div class="leyenda">${ORDEN_VER.map((k) => `<div>${chipVer(k)}<span>${esc(VER[k].d)}</span></div>`).join('')}</div>
        <p>Es un análisis orientativo hecho con fuentes públicas, no un dictamen jurídico. No valora si una medida es buena o mala; solo qué necesita y con qué choca.</p>
        <h2>La aritmética parlamentaria</h2>
        <p>${esc(E.estado)} En el Congreso: ${E.congreso.partidos.map((x) => `${esc(x[0])} ${x[1]}`).join(', ')}. ${esc(E.senado.nota)}</p>
        <p>Fuentes: ${E.fuentes.map(([t, u]) => `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(t)}</a>`).join(' · ')}.</p>
        <h2>Lo que es nuestro y lo que no</h2>
        <ul>
          <li><strong>Literal, del partido:</strong> las citas, en letra con serifa, y el texto entero de cada extracto, con su página.</li>
          <li><strong>Nuestro:</strong> los títulos de objetivos y medidas, los matices y el análisis de viabilidad. Van en letra de palo seco, como el resto de la interfaz.</li>
        </ul>
        <h2>Lo que esta web no dice</h2>
        <p>Que dos partidos prometan lo mismo no garantiza que se apruebe. Tampoco que lo que propone uno solo no vaya a pasar, sobre todo siendo el PP el socio mayor. La web ordena lo que dicen los programas y lo que dicen las normas; no predice.</p>
        <p>Si ves una medida mal emparejada, un obstáculo mal fundamentado o un texto que no es neutral, avisa.</p>
        <h2>Licencias</h2>
        <p>Código, MIT. Objetivos, medidas, matices y análisis, CC BY 4.0. Los programas electorales son de cada partido.</p>
      </div>`;
  }

  function vBuscar(q) {
    const t = norm(q.trim());
    if (t.length < 3) return `<div class="cab"><h1>Buscar</h1><p class="lead">Escribe al menos tres letras en el buscador.</p></div>`;
    const txt = (x) => norm([x.t, x.z || '', ...x.a.map((c) => c[1]), ...x.b.map((c) => c[1]), V[x.i] ? V[x.i].res : ''].join(' '));
    const co = COMUNES.filter((m) => txt(m).includes(t));
    const so = D.medidas.filter((m) => m.q !== 'ambos' && txt(m).includes(t));
    const ob = D.objetivos.filter((o) => norm(o.t).includes(t));
    const ch = D.choques.filter((c) => txt(c).includes(t));
    const tot = co.length + so.length + ob.length + ch.length;
    return `<div class="cab"><h1>«${esc(q)}»</h1><p class="lead">${tot ? plural(tot, '{n} resultado', '{n} resultados') : 'Nada. Prueba con otra palabra.'}</p></div>
      ${co.length ? `<section class="sec"><div class="sec-h"><h2>Medidas de los dos<span class="c">${co.length}</span></h2></div><ul class="fms">${co.map((m) => filaComun(m)).join('')}</ul></section>` : ''}
      ${ob.length ? `<section class="sec"><div class="sec-h"><h2>Objetivos<span class="c">${ob.length}</span></h2></div><ul class="lista-t">${ob.map((o) => `<li><a href="#/o/${o.i}">${esc(o.t)}</a></li>`).join('')}</ul></section>` : ''}
      ${ch.length ? `<section class="sec"><div class="sec-h"><h2>Choques<span class="c">${ch.length}</span></h2></div><div class="fichas">${ch.map((c) => tarjetaChoque(c)).join('')}</div></section>` : ''}
      ${so.length ? `<section class="sec"><div class="sec-h"><h2>De un solo partido<span class="c">${so.length}</span></h2></div><ul class="fss">${so.map(filaSola).join('')}</ul></section>` : ''}`;
  }

  const vNoExiste = () => '<div class="cab"><h1>Esta página no existe</h1><p class="lead"><a href="#/">Volver al inicio</a></p></div>';

  /* ---------- Subrayar la cita dentro del extracto entero ---------- */
  function subrayar(el, cita) {
    if (el.dataset.hecho) return;
    el.dataset.hecho = '1';
    const nodos = [];
    const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    while (w.nextNode()) if (w.currentNode.nodeValue.trim()) nodos.push(w.currentNode);
    let plano = '';
    const mapa = [];
    nodos.forEach((n, k) => { const s = n.nodeValue; for (let j = 0; j < s.length; j++) if (!/\s/.test(s[j])) { plano += s[j]; mapa.push([k, j]); } });
    const buscado = cita.replace(/[\s*_]+/g, '');
    const i = buscado ? plano.indexOf(buscado) : -1;
    if (i < 0) return;
    const [n0, o0] = mapa[i];
    const [n1, o1] = mapa[i + buscado.length - 1];
    for (let k = n1; k >= n0; k--) {
      const n = nodos[k];
      const r = document.createRange();
      r.setStart(n, k === n0 ? o0 : 0);
      r.setEnd(n, k === n1 ? o1 + 1 : n.nodeValue.length);
      const m = document.createElement('mark');
      m.className = 'subr';
      r.surroundContents(m);
    }
  }

  /* ---------- Rutas ---------- */
  function ruta() {
    const h = decodeURIComponent(location.hash.replace(/^#\/?/, ''));
    const [r, a] = h.split('/');
    return { r: r || 'inicio', a: a || '' };
  }
  const NAV = { inicio: 'inicio', medidas: 'inicio', m: 'inicio', negociaran: 'negociaran', objetivos: 'negociaran', chocan: 'negociaran', x: 'negociaran', o: 'temas', solo: 'temas', temas: 'temas', tema: 'temas' };
  let anterior = '';
  function render() {
    const { r, a } = ruta();
    const vistas = {
      inicio: () => vInicio(''), medidas: () => vInicio(a), negociaran: () => vNegociaran(a), objetivos: () => vNegociaran(''), chocan: () => vNegociaran('choques'), solo: vTemas,
      temas: vTemas, tema: () => vTema(a), m: () => vMedida(a), o: () => vObjetivo(a), x: () => vChoque(a), metodo: vMetodo, buscar: () => vBuscar(a),
    };
    main.innerHTML = (vistas[r] || vNoExiste)();
    document.body.dataset.ruta = r;
    $$('.nav a').forEach((x) => (x.dataset.nav === NAV[r] ? x.setAttribute('aria-current', 'page') : x.removeAttribute('aria-current')));
    const h1 = $('h1', main);
    document.title = r === 'inicio' || !h1 ? 'Coalición 29N' : `${h1.textContent} · Coalición 29N`;
    if (r === 'buscar') $('#q').value = a;
    // Al cambiar un filtro, quedarse en la lista; en lo demás, volver arriba
    if (((r === 'medidas' && (anterior === 'medidas' || anterior === 'inicio')) || (r === 'negociaran' && anterior === 'negociaran')) && $('#lista')) $('#lista').scrollIntoView();
    else window.scrollTo(0, 0);
    anterior = r;
  }

  document.addEventListener('click', (ev) => {
    const t = ev.target;
    const fila = t.closest('tr[data-href]');
    if (fila && !t.closest('a')) { location.hash = fila.dataset.href; return; }
    const s = t.closest('[data-salto]');
    if (s) {
      const el = document.getElementById(s.dataset.salto);
      if (el) {
        ev.preventDefault();
        const d = el.closest('details');
        if (d) d.open = true;
        el.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'center' });
      }
      return;
    }
    const v = t.closest('[data-ver]');
    if (v) { location.hash = v.dataset.ver === 'todas' ? '#/medidas' : `#/medidas/${v.dataset.ver}`; return; }
    const n = t.closest('[data-neg]');
    if (n) location.hash = n.dataset.neg === 'todo' ? '#/negociaran' : `#/negociaran/${n.dataset.neg}`;
  });
  document.addEventListener('toggle', (ev) => {
    const d = ev.target;
    if (d.matches && d.matches('details.ent[open]') && d.dataset.cita) subrayar($('.ex-txt', d), d.dataset.cita);
  }, true);
  $('form.busca').addEventListener('submit', (ev) => {
    ev.preventDefault();
    const q = $('#q').value.trim();
    if (q) location.hash = `#/buscar/${encodeURIComponent(q)}`;
  });

  $('#pie').innerHTML = `<div class="pie-in">
    <p><a href="#/metodo">Cómo se hizo</a> · Las citas son literales; los títulos y el análisis de viabilidad son nuestros y orientativos, no un dictamen. Extractos de <a href="${esc(D.origen.url)}" target="_blank" rel="noopener">Programas 29N</a>.</p>
    <p>Programas: ${D.partidos.map((p) => `<a href="${esc(p.fuente)}" target="_blank" rel="noopener">${esc(p.corto)}, «${esc(p.titulo)}»</a> (${p.paginas} págs.)`).join(' · ')}. Datos generados el ${esc(D.generado)}.</p>
  </div>`;

  window.addEventListener('hashchange', render);
  render();
})();
