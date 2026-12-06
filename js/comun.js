/* Astillero Software · comportamiento común de la portada y las páginas de las apps.
   Navidad: del 1 de diciembre al 6 de enero (ambos incluidos) se añade la clase .navidad a <html>,
   una felicitación en el pie y unos destellos dorados que caen en la primera pantalla.
   Para verla fuera de fechas: añadir ?navidad a la dirección. */
(() => {
  "use strict";
  /* la mascota de WhatsApp saluda con su globo un momento al llegar (una vez por visita) */
  const wa = document.querySelector(".boton-wa");
  if (wa) {
    let visto = false;
    try { visto = sessionStorage.getItem("astillero.wa") === "1"; sessionStorage.setItem("astillero.wa", "1"); } catch (e) {}
    if (!visto) { setTimeout(() => wa.classList.add("wa-hola"), 2500); setTimeout(() => wa.classList.remove("wa-hola"), 8500); }
  }

  const hoy = new Date(), mes = hoy.getMonth(), dia = hoy.getDate();
  const forzada = /[?&]navidad\b/.test(location.search);
  const enFechas = mes === 11 || (mes === 0 && dia <= 6);
  if (!enFechas && !forzada) return;

  document.documentElement.classList.add("navidad");

  /* segundo juego de luces de la guirnalda y guirnalda recogida al bajar */
  const cab = document.querySelector("header.top");
  if (cab && !cab.querySelector(".luces-b")) { const l = document.createElement("span"); l.className = "luces-b"; l.setAttribute("aria-hidden", "true"); cab.appendChild(l); }
  const recoger = () => document.documentElement.classList.toggle("navidad-abajo", scrollY > 80);
  addEventListener("scroll", recoger, { passive: true }); recoger();

  /* felicitación en el pie */
  const pie = document.querySelector("footer");
  if (pie && !pie.querySelector(".felicitacion")) {
    const anio = mes === 11 ? hoy.getFullYear() + 1 : hoy.getFullYear();
    const p = document.createElement("p");
    p.className = "felicitacion";
    p.innerHTML = "<i>✦</i> Felices fiestas y feliz " + anio + " <i>✦</i>";
    pie.prepend(p);
  }

  /* destellos dorados que caen, solo en la primera pantalla */
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const lienzo = document.createElement("canvas");
  lienzo.className = "nieve";
  lienzo.setAttribute("aria-hidden", "true");
  document.body.appendChild(lienzo);
  const ctx = lienzo.getContext("2d");
  if (!ctx) return;
  let ancho = 0, alto = 0, ppp = 1, copos = [], activo = true, id = 0;
  const oro = () => getComputedStyle(document.documentElement).getPropertyValue("--oro").trim() || "#C9A45C";
  let color = oro();
  const crear = (arriba) => ({
    x: Math.random() * ancho,
    y: arriba ? -10 : Math.random() * alto,
    r: 0.7 + Math.random() * 1.8,
    v: 0.18 + Math.random() * 0.45,
    o: 0.25 + Math.random() * 0.5,
    f: Math.random() * Math.PI * 2,
    estrella: Math.random() < 0.14
  });
  const medir = () => {
    ppp = Math.min(window.devicePixelRatio || 1, 2);
    ancho = innerWidth; alto = innerHeight;
    lienzo.width = ancho * ppp; lienzo.height = alto * ppp;
    lienzo.style.width = ancho + "px"; lienzo.style.height = alto + "px";
    ctx.setTransform(ppp, 0, 0, ppp, 0, 0);
    const n = Math.round(Math.min(34, ancho / 40));
    copos = Array.from({ length: n }, () => crear(false));
    color = oro();
  };
  const dibujarEstrella = (x, y, r) => {
    const s = r * 2.6;
    ctx.beginPath();
    ctx.moveTo(x, y - s); ctx.lineTo(x + s * .22, y - s * .22); ctx.lineTo(x + s, y); ctx.lineTo(x + s * .22, y + s * .22);
    ctx.lineTo(x, y + s); ctx.lineTo(x - s * .22, y + s * .22); ctx.lineTo(x - s, y); ctx.lineTo(x - s * .22, y - s * .22);
    ctx.closePath(); ctx.fill();
  };
  const paso = () => {
    id = 0;
    if (!activo || document.hidden) return;
    ctx.clearRect(0, 0, ancho, alto);
    ctx.fillStyle = color;
    for (const c of copos) {
      c.y += c.v; c.f += 0.012; c.x += Math.sin(c.f) * 0.25;
      if (c.y > alto + 10) Object.assign(c, crear(true));
      ctx.globalAlpha = c.o * (0.75 + 0.25 * Math.sin(c.f * 3));
      if (c.estrella) dibujarEstrella(c.x, c.y, c.r);
      else { ctx.beginPath(); ctx.arc(c.x, c.y, c.r, 0, Math.PI * 2); ctx.fill(); }
    }
    ctx.globalAlpha = 1;
    id = requestAnimationFrame(paso);
  };
  const seguir = () => { if (!id && activo && !document.hidden) id = requestAnimationFrame(paso); };
  const alDesplazar = () => {
    const visible = scrollY < innerHeight * 0.9;
    lienzo.style.opacity = visible ? "1" : "0";
    if (visible !== activo) { activo = visible; seguir(); }
  };
  medir();
  addEventListener("resize", medir, { passive: true });
  addEventListener("scroll", alDesplazar, { passive: true });
  document.addEventListener("visibilitychange", seguir);
  /* el color dorado cambia con el tema claro/oscuro */
  new MutationObserver(() => { color = oro(); }).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  alDesplazar(); seguir();
})();
