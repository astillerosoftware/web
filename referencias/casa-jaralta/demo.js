/* Casa Jaralta · web de demostración de Astillero Software (taberna ficticia).
   Carta con alérgenos y filtro, menú del día según el día de la semana, «abierto ahora»,
   simulación de la zona privada (marcar agotado) y reserva de mesa (no envía nada). */
(() => {
  "use strict";
  const $ = s => document.querySelector(s);
  const esc = t => String(t).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const toast = txt => { const t = $("#toast"); t.textContent = txt; t.classList.add("ver"); clearTimeout(toast.h); toast.h = setTimeout(() => t.classList.remove("ver"), 2400); };
  const euros = n => n.toFixed(2).replace(".", ",") + " €";

  /* ---------- alérgenos (los 14 de declaración obligatoria) ---------- */
  const ALERGENOS = {
    gluten: "Gluten", lacteos: "Lácteos", huevo: "Huevo", frutos: "Frutos de cáscara", sulfitos: "Sulfitos",
    pescado: "Pescado", crustaceos: "Crustáceos", moluscos: "Moluscos", apio: "Apio", mostaza: "Mostaza",
    sesamo: "Sésamo", soja: "Soja", cacahuetes: "Cacahuetes", altramuces: "Altramuces"
  };

  /* ---------- carta ---------- */
  const CARTA = [
    { id: "picar", nombre: "Para picar", platos: [
      { id: "jamon", n: "Jamón ibérico de bellota", d: "Cortado a cuchillo, con picos de la casa.", p: 22, media: 12, al: ["gluten"], casa: true },
      { id: "queso", n: "Queso de cabra curado", d: "De la quesería del pueblo, con aceite de la sierra.", p: 12, media: 7, al: ["lacteos"] },
      { id: "chacinas", n: "Tabla de chacinas", d: "Caña de lomo, salchichón y chorizo ibéricos.", p: 16, al: ["sulfitos"] },
      { id: "croquetas", n: "Croquetas de puchero", d: "Seis croquetas cremosas, como las de casa.", p: 9.5, al: ["gluten", "lacteos", "huevo", "apio"], casa: true },
      { id: "salmorejo", n: "Salmorejo", d: "Con huevo duro y virutas de jamón.", p: 7.5, al: ["gluten", "huevo"] }
    ]},
    { id: "raciones", nombre: "Cuchara y raciones", platos: [
      { id: "migas", n: "Migas serranas", d: "Con su chorizo, panceta y uvas.", p: 11, al: ["gluten"] },
      { id: "setas", n: "Setas de temporada", d: "Salteadas con ajo y huevo de corral. Según lo que traiga el monte.", p: 14, al: ["huevo"], casa: true },
      { id: "garbanzos", n: "Garbanzos con espinacas", d: "Guiso tradicional, receta de la abuela.", p: 9, al: ["apio"] },
      { id: "sopa", n: "Sopa de tomate", d: "Con pan del día e higos, como se hace en la sierra.", p: 8, al: ["gluten"] }
    ]},
    { id: "carnes", nombre: "Ibérico y carnes", platos: [
      { id: "presa", n: "Presa ibérica a la brasa", d: "Con patatas a lo pobre y pimientos.", p: 19, al: [], casa: true },
      { id: "secreto", n: "Secreto ibérico", d: "Al punto, con sal en escamas.", p: 17, al: [] },
      { id: "carrillada", n: "Carrillada al vino tinto", d: "Cocinada a fuego lento con puré de patata.", p: 15, al: ["sulfitos", "lacteos", "apio"] },
      { id: "solomillo", n: "Solomillo con salsa de queso", d: "Solomillo ibérico con queso de la tierra.", p: 18, al: ["lacteos", "gluten"] }
    ]},
    { id: "postres", nombre: "Postres", platos: [
      { id: "polea", n: "Poleá", d: "Gachas dulces con canela y picatostes.", p: 5.5, al: ["gluten", "lacteos"], casa: true },
      { id: "castanas", n: "Castañas en almíbar", d: "Castañas del valle con nata.", p: 5.5, al: ["lacteos"] },
      { id: "tocino", n: "Tocino de cielo", d: "Con caramelo tostado.", p: 5, al: ["huevo"] },
      { id: "fruta", n: "Fruta de temporada", d: "La que esté en su punto.", p: 4, al: [] }
    ]},
    { id: "bebidas", nombre: "Bebidas", platos: [
      { id: "tinto", n: "Vino tinto de la tierra", d: "Copa o botella.", p: 3, botella: 16, al: ["sulfitos"] },
      { id: "blanco", n: "Vino blanco afrutado", d: "Copa o botella.", p: 3, botella: 15, al: ["sulfitos"] },
      { id: "cerveza", n: "Caña de cerveza", d: "Bien tirada.", p: 2, al: ["gluten"] },
      { id: "agua", n: "Agua de manantial", d: "Botella de 50 cl.", p: 1.5, al: [] }
    ]}
  ];
  const agotados = new Set(["setas"]);
  const evitar = new Set();
  let seccion = CARTA[0].id;

  const pestanas = $("#pestanas");
  pestanas.innerHTML = CARTA.map((s, i) => `<button role="tab" id="t-${s.id}" aria-controls="platos" aria-selected="${i === 0}" data-s="${s.id}">${esc(s.nombre)}</button>`).join("");
  pestanas.addEventListener("click", e => {
    const b = e.target.closest("button[data-s]"); if (!b) return;
    seccion = b.dataset.s;
    pestanas.querySelectorAll("button").forEach(x => x.setAttribute("aria-selected", x === b));
    pintarCarta();
  });
  pestanas.addEventListener("keydown", e => {
    if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
    const bs = [...pestanas.querySelectorAll("button")], i = bs.findIndex(b => b.dataset.s === seccion);
    const sig = bs[(i + (e.key === "ArrowRight" ? 1 : bs.length - 1)) % bs.length]; sig.focus(); sig.click();
  });

  $("#alergChips").innerHTML = Object.entries(ALERGENOS).map(([k, v]) => `<label><input type="checkbox" value="${k}">${esc(v)}</label>`).join("");
  $("#alergChips").addEventListener("change", e => {
    const v = e.target.value; e.target.checked ? evitar.add(v) : evitar.delete(v);
    $("#alergCuenta").textContent = evitar.size ? (evitar.size === 1 ? "1 marcada" : evitar.size + " marcadas") : "Ninguna marcada";
    pintarCarta();
  });

  function pintarCarta() {
    const s = CARTA.find(x => x.id === seccion);
    const visibles = s.platos.filter(p => !p.al.some(a => evitar.has(a)));
    const ocultos = s.platos.length - visibles.length;
    $("#platos").setAttribute("aria-labelledby", "t-" + s.id);
    $("#platos").innerHTML = visibles.map(p => `
      <article class="plato${agotados.has(p.id) ? " agotado" : ""}">
        <div>${p.casa ? '<span class="marca-casa">★ De la casa</span>' : ""}<h3>${esc(p.n)}</h3></div>
        <div class="pr">${euros(p.p)}${p.media ? `<small>Media: ${euros(p.media)}</small>` : ""}${p.botella ? `<small>Botella: ${euros(p.botella)}</small>` : ""}</div>
        <p>${esc(p.d)}</p>
        <div class="al">${p.al.length ? p.al.map(a => `<span>${esc(ALERGENOS[a])}</span>`).join("") : "<span>Sin alérgenos declarados</span>"}</div>
      </article>`).join("") +
      (ocultos ? `<p class="vacio" style="grid-column:1/-1">${ocultos === 1 ? "Hay 1 plato oculto" : `Hay ${ocultos} platos ocultos`} en esta sección por las alergias que has marcado.</p>` : "") +
      (!visibles.length && !ocultos ? '<p class="vacio">No hay platos en esta sección.</p>' : "");
  }
  pintarCarta();

  /* ---------- simulación de la zona privada: marcar agotado ---------- */
  const enGestion = ["jamon", "croquetas", "setas", "presa", "polea"];
  const todos = CARTA.flatMap(s => s.platos);
  const gPant = $("#gPant");
  const pintarGestion = () => {
    gPant.querySelectorAll(".fila,.aviso").forEach(n => n.remove());
    enGestion.forEach(id => {
      const p = todos.find(x => x.id === id), ag = agotados.has(id);
      const f = document.createElement("div"); f.className = "fila";
      f.innerHTML = `<span>${esc(p.n)}<em>${ag ? "Agotado: no se puede pedir" : euros(p.p) + " · disponible"}</em></span><button class="inter" type="button" aria-pressed="${ag}" aria-label="Marcar ${esc(p.n)} como agotado" data-id="${id}"></button>`;
      gPant.appendChild(f);
    });
    const a = document.createElement("p"); a.className = "aviso"; a.textContent = "Los cambios se ven al momento en la carta de arriba";
    gPant.appendChild(a);
  };
  gPant.addEventListener("click", e => {
    const b = e.target.closest(".inter"); if (!b) return;
    const id = b.dataset.id, p = todos.find(x => x.id === id);
    agotados.has(id) ? agotados.delete(id) : agotados.add(id);
    pintarGestion(); pintarCarta();
    toast(agotados.has(id) ? `«${p.n}» marcado como agotado` : `«${p.n}» vuelve a la carta`);
  });
  pintarGestion();

  /* ---------- horario y «abierto ahora» ---------- */
  // 0 = domingo. Franjas en minutos desde medianoche. Lunes, cerrado por descanso.
  const DIAS = ["Domingo", "Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado"];
  const H = (h, m = 0) => h * 60 + m;
  const HORARIO = {
    0: [[H(12, 30), H(16, 30)]],
    1: [],
    2: [[H(13), H(16)], [H(20), H(23)]], 3: [[H(13), H(16)], [H(20), H(23)]], 4: [[H(13), H(16)], [H(20), H(23)]],
    5: [[H(13), H(16)], [H(20), H(24)]], 6: [[H(12, 30), H(16, 30)], [H(20), H(24)]]
  };
  const hhmm = m => `${String(Math.floor(m / 60) % 24).padStart(2, "0")}:${String(m % 60).padStart(2, "0")}`;
  const ahora = new Date(), hoy = ahora.getDay(), min = ahora.getHours() * 60 + ahora.getMinutes();
  const orden = [1, 2, 3, 4, 5, 6, 0];
  $("#horario").innerHTML = orden.map(d => `<li class="${d === hoy ? "hoy" : ""}"><span>${DIAS[d]}${d === hoy ? " · hoy" : ""}</span><span>${HORARIO[d].length ? HORARIO[d].map(([a, b]) => hhmm(a) + "–" + hhmm(b)).join(" y ") : "Cerrado por descanso"}</span></li>`).join("");
  const franja = HORARIO[hoy].find(([a, b]) => min >= a && min < b);
  const abierto = $("#abierto"), txt = $("#abiertoTxt");
  if (franja) { abierto.classList.add("si"); txt.innerHTML = `Abierto<span class="largo"> · hasta las ${hhmm(franja[1])}</span>`; }
  else {
    let prox = null;
    for (let k = 0; k < 7 && !prox; k++) {
      const d = (hoy + k) % 7;
      const f = HORARIO[d].find(([a]) => k > 0 || a > min);
      if (f) prox = { d, a: f[0], k };
    }
    txt.innerHTML = prox ? `Cerrado<span class="largo"> · abre ${prox.k === 0 ? "hoy" : prox.k === 1 ? "mañana" : "el " + DIAS[prox.d].toLowerCase()} a las ${hhmm(prox.a)}</span>` : "Cerrado";
  }

  /* ---------- menú del día (de martes a viernes, que el lunes se descansa) ---------- */
  const MENUS = {
    2: { p: ["Salmorejo con virutas de jamón", "Ensalada de la huerta", "Sopa de tomate"], s: ["Carrillada al vino tinto", "Bacalao con tomate", "Pollo de corral al ajillo"] },
    3: { p: ["Garbanzos con espinacas", "Revuelto de setas", "Gazpacho"], s: ["Presa a la brasa", "Merluza en salsa verde", "Albóndigas caseras"] },
    4: { p: ["Migas serranas", "Crema de calabaza", "Ensaladilla"], s: ["Secreto ibérico", "Calamares en su tinta", "Pisto con huevo"] },
    5: { p: ["Lentejas estofadas", "Ensalada templada de queso de cabra", "Sopa de picadillo"], s: ["Lomo en manteca", "Dorada a la sal", "Berenjenas rellenas"] }
  };
  const fecha = ahora.toLocaleDateString("es-ES", { weekday: "long", day: "numeric", month: "long" });
  $("#mdiaFecha").textContent = "Hoy, " + fecha;
  const m = MENUS[hoy];
  $("#mdia").innerHTML = m ? `
    <div class="pizarra">
      <div><h3>De primero</h3><ul>${m.p.map(x => `<li>${esc(x)}</li>`).join("")}</ul></div>
      <div><h3>De segundo</h3><ul>${m.s.map(x => `<li>${esc(x)}</li>`).join("")}</ul></div>
      <div><h3>Y además</h3><ul><li>Postre casero o café</li><li>Pan de pueblo</li><li>Bebida: vino, cerveza, agua o refresco</li></ul></div>
    </div>
    <div class="mdia-pie"><span class="precio">${euros(14.5)}<small>IVA incluido</small></span><p>Solo a mediodía, de martes a viernes.</p></div>` :
    `<p class="cerrado">${hoy === 1 ? "Hoy lunes descansamos. Volvemos mañana con el menú del día." : "El menú del día es de martes a viernes. Hoy te esperamos con la carta y las raciones."}</p>`;

  /* ---------- reserva de mesa (demostración: no envía nada) ---------- */
  const rDia = $("#rDia"), rHora = $("#rHora");
  const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  rDia.min = iso(ahora); rDia.value = iso(ahora);
  const pintarHoras = () => {
    const d = rDia.value ? new Date(rDia.value + "T12:00:00") : ahora;
    const franjas = HORARIO[d.getDay()];
    const esHoy = rDia.value === iso(ahora);
    const horas = [];
    franjas.forEach(([a, b]) => { for (let t = a; t <= b - 90; t += 30) if (!esHoy || t > min + 30) horas.push(t); });
    rHora.innerHTML = horas.length ? horas.map(t => `<option value="${hhmm(t)}">${hhmm(t)}</option>`).join("") : '<option value="">Ese día no hay mesas</option>';
  };
  rDia.addEventListener("change", pintarHoras); pintarHoras();
  let personas = 2;
  $("#rPers").innerHTML = [1, 2, 3, 4, 5, 6, 7, 8].map(n => `<button type="button" aria-pressed="${n === personas}" data-n="${n}">${n}</button>`).join("");
  $("#rPers").addEventListener("click", e => {
    const b = e.target.closest("button[data-n]"); if (!b) return;
    personas = +b.dataset.n; $("#rPers").querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b));
  });
  $("#fReserva").addEventListener("submit", e => {
    e.preventDefault();
    const nom = $("#rNom").value.trim(), tel = $("#rTel").value.trim();
    if (!rHora.value) { toast("Elige un día en que estemos abiertos"); rDia.focus(); return; }
    if (nom.length < 2) { toast("Dinos a nombre de quién va la mesa"); $("#rNom").focus(); return; }
    if (tel.replace(/\D/g, "").length < 9) { toast("Revisa el teléfono"); $("#rTel").focus(); return; }
    const d = new Date(rDia.value + "T12:00:00").toLocaleDateString("es-ES", { weekday: "long", day: "numeric", month: "long" });
    const h = $("#rHecho"); h.hidden = false;
    h.innerHTML = `<b>¡Apuntado, ${esc(nom.split(" ")[0])}!</b> Mesa para ${personas} el ${esc(d)} a las ${esc(rHora.value)}. En la web real, el bar recibe la reserva al momento y te la confirma por WhatsApp. <em>(Demostración: no se ha enviado nada.)</em>`;
    h.scrollIntoView({ block: "nearest", behavior: "smooth" });
  });
})();
