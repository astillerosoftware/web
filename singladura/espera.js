/* Astillero Software · lista de espera de Singladura (página /singladura/).
   Envía el apunte por el mismo canal que el formulario de contacto de la portada: llega por correo
   a hola@astillerosoftware.es y el equipo responde en persona con la invitación. */
(() => {
  "use strict";
  const API_CONTACTO = "https://cuaderna-jam-gwhugrdqcub6e9ba.swedencentral-01.azurewebsites.net/api/contacto";
  const $ = s => document.querySelector(s);
  const form = $("#fEspera");
  if (!form) return;
  const resp = $("#eResp"), boton = $("#eEnviar");
  const decir = (texto, clase) => { resp.hidden = false; resp.className = "resp " + clase; resp.textContent = texto; };
  const correoValido = v => /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v);

  form.addEventListener("submit", async e => {
    e.preventDefault();
    const email = $("#eEmail").value.trim();
    const nombre = $("#eNombre").value.trim();
    const viaje = $("#eViaje").value.trim();
    if (!correoValido(email)) { decir("Revisa el correo: así no nos llegaría la invitación.", "mal"); $("#eEmail").focus(); return; }
    if (!$("#eAcepto").checked) { decir("Marca la casilla para que podamos escribirte.", "mal"); $("#eAcepto").focus(); return; }
    const mensaje = "Quiero apuntarme a la lista de espera de Singladura." + (viaje ? "\nMi próximo viaje: " + viaje : "") + "\n(Enviado desde astillerosoftware.es/singladura)";
    const datos = { nombre: nombre || "Lista de espera de Singladura", empresa: "", email, tel: "", mensaje, web: $("#eWeb").value };
    boton.disabled = true; boton.textContent = "Apuntándote…";
    let ok = false;
    try {
      const r = await fetch(API_CONTACTO, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(datos) });
      ok = r.ok;
    } catch (err) { ok = false; }
    boton.disabled = false; boton.textContent = "Apuntarme a la lista de espera";
    if (ok) {
      decir((nombre ? "¡Hecho, " + nombre.split(" ")[0] + "! " : "¡Hecho! ") + "Ya estás en la lista. Te escribiremos a " + email + " con tu invitación en cuanto haya plaza.", "ok");
      form.reset();
    } else {
      decir("No hemos podido apuntarte desde aquí. Escríbenos a hola@astillerosoftware.es o por WhatsApp y te apuntamos nosotros.", "mal");
    }
  });
})();
