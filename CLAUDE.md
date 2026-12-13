# CLAUDE.md · Web de Astillero Software (astillerosoftware.es)

Guía rápida para trabajar en este repositorio. Textos en español de España, claros y sin jerga.
Este repositorio es **público**: aquí no se escribe nada interno (clientes, precios, acuerdos, claves).

## Qué es
Web corporativa estática de Astillero Software: servicios, apps propias (Cuaderna, Cucharón, Singladura),
trabajos de referencia (webs de demostración de negocios ficticios), método, configurador «Tu proyecto»,
preguntas y formulario de contacto. Sin framework ni paso de compilación: HTML, CSS y JS a mano.

## Publicación
- Cloudflare Workers con assets estáticos (`wrangler.jsonc`, `assets.directory = "./"`). **Cada push a `main` se publica solo**
  (Workers Builds; el resultado aparece como checks del commit en GitHub). `.assetsignore` deja fuera `.git`, `wrangler.jsonc` y este archivo.
- Dominio `astillerosoftware.es` (registrado en DonDominio). `_redirects` para URL retiradas (p. ej. `/nido/` → `/#proyectos`).
- Antes de subir: probar en local (`python3 -m http.server`) con Chrome, en ancho de PC y de móvil, sin errores en consola.

## Mapa
```
index.html                 portada (CSS en <style> dentro; JS en js/portada.js)
js/portada.js              toda la lógica de la portada (menú, tema, aviso de novedades, pestañas de las apps, configurador, formulario)
js/tema.js                 aplica el tema claro/oscuro guardado antes de pintar (se carga en <head>)
paginas.css                estilos comunes de las páginas interiores
comun.css + js/comun.js    comunes a portada y páginas de apps: botón flotante de WhatsApp y decoración de Navidad
cuaderna/ cucharon/ singladura/   página propia de cada app (enlazan a la app en su subdominio *.astillerosoftware.es)
cuaderna/cuaderna.mp4 + video-portada.jpg   vídeo de 1 minuto (copia del de cuaderna.astillerosoftware.es/bienvenida/; si cambia allí, copiarlo aquí)
referencias/<demo>/        webs de demostración (carnes-valdehierro, policlinica-vereda, talleres-biela, casa-jaralta), cada una con su demo.js
referencias/casa-jaralta/qr-carta.svg   QR real que abre la carta de la demo (generado con ReportLab; comprobado con OpenCV)
singladura/espera.js       lista de espera de Singladura: envía por el canal del formulario de contacto (llega a hola@)
referencias/demo-astillero.js     común a las demos: botón fijo para volver a Astillero y cierre al final
privacidad.html aviso-legal.html cookies.html   textos legales
fuentes/                   tipografías propias (woff) y fuentes.css
sitemap.xml robots.txt og.png favicon.svg favicon-firma.png CNAME _redirects
```

## Reglas
- **CSP estricta** en `<meta http-equiv="Content-Security-Policy">` de **cada** página, justo tras `<meta charset>`.
  Nada de `<script>` en línea ni `onclick=""`: todo JS va en archivos `.js` propios. Solo se permite en línea `application/ld+json`.
  Estilos en línea sí están permitidos (`style-src 'unsafe-inline'`). Si se añade un recurso externo, hay que añadir su dominio a la CSP de todas las páginas.
  Comprobar que no salen errores «Refused to…» en consola. Nota objetivo en Mozilla Observatory: A+.
- **Página nueva** = CSP + `<script src="/js/tema.js">` en `<head>` + aviso de Cloudflare Web Analytics antes de `</body>` + entrada en `sitemap.xml`
  + enlace en el menú y el pie de todas las páginas.
- **Analítica**: Cloudflare Web Analytics, sin cookies (`static.cloudflareinsights.com/beacon.min.js`, mismo token en todas las páginas).
  Todas las páginas deben medir visitas. No se usan Google Analytics ni cookies.
- **Aviso «Nuevo» de la portada** (arriba del todo): se monta solo con los bloques que llevan `data-novedad="AAAA-MM-DD"` y
  `data-novedad-txt="Texto"` (más un `id`). Rota entre las 3 novedades de los últimos 30 días; si no hay ninguna, muestra la última como «Novedad».
  Para anunciar algo, basta con poner esos atributos al bloque nuevo.
- **Productos en la portada**: secciones `.proy` que alternan el móvil a derecha e izquierda (`.proy-b` = móvil a la izquierda).
  Si se quita o añade un producto, revisar que siga alternando y que la primera tras otra lleve `border-top:0`.
  La etiqueta `.etq` con `data-etq-auto` pone «Producto propio · nuevo» los 30 días siguientes al `data-novedad` de su sección
  y luego «en uso» (en el HTML se escribe «en uso»). Producto nuevo = ponerle `data-etq-auto` y fecha a la sección.
- **Formulario de contacto**: envía por `fetch` a `https://cuaderna-jam-gwhugrdqcub6e9ba.swedencentral-01.azurewebsites.net/api/contacto`
  (servidor de Cuaderna, que reenvía el correo). Ese dominio está en `connect-src`. En pruebas, interceptar la petición para no mandar mensajes reales.
- **Enlace a Google Play de Cuaderna**: `https://play.google.com/store/apps/details?id=es.astillerosoftware.cuaderna`. Es el botón principal
  en la portada y en `/cuaderna/` (clase `btn-play`, icono de triángulo propio, no el logotipo de Google). El navegador queda como segunda opción.
- **WhatsApp**: botón flotante `.boton-wa` con la mascota propia de Astillero. En Navidad es la ilustración `mascota-navidad.webp` (recortada
  de la imagen que hizo Astillero con `python3 herramientas/mascota.py ORIGINAL.jpg`, que genera también `mascota-navidad-guino.webp` y `mascota-navidad-mano.webp`;
  la normal va sin mano; cada pocos segundos guiña, sonríe con la boca cerrada y saca la mano agitándola para saludar; se balancea y salta al pasar el ratón); el resto del año, el dibujo vectorial (bocadillo verde que guiña y saluda;
  `.wa` ya lo usa la portada para otra cosa). Enlace `wa.me/34722572351` con un mensaje inicial distinto por página, en la portada y en las
  páginas de las apps, y el número en la sección de contacto y en el menú móvil de la portada. No va en las demos ni en los textos legales.
- **Navidad**: `js/comun.js` pone la clase `.navidad` del 1 de diciembre al 6 de enero (se quita sola): guirnalda de pino con lazos, piñas,
  bolas y luces que parpadean colgando de la cabecera (más fina al bajar) y encima del pie, estrella en el logotipo, destellos dorados en la
  primera pantalla y felicitación en el pie. La guirnalda está en `navidad/` y se genera con `python3 herramientas/guirnalda.py`
  (carpeta que no se publica). Para verla fuera de fechas: `?navidad`.
  Respeta «reducir movimiento». Página nueva de app = enlazar `/comun.css` y `/js/comun.js` y poner el botón `.boton-wa`.
- **Teléfono**: enlace de llamada `tel:+34722572351` en la cabecera de la portada (`.llamar`: icono; con el número a partir de 1440 px),
  en el menú móvil y en la sección de contacto. El menú completo de la cabecera sale desde 1060 px (antes, el botón de menú).
- **Imágenes**: todas con texto alternativo (`alt`) que diga qué se ve; la auditoría del portal cuenta como fallo las que no lo llevan.
- **Botón de cabecera**: «Pide presupuesto» (en móvil, «Presupuesto»), que lleva al configurador `#configurador`. El contacto rápido es WhatsApp.
- **Caché**: `comun.css`, `js/comun.js` y las imágenes de `navidad/` llevan `?v=AAAAMMDDx`. Al cambiarlos, subir ese número en todas
  las páginas y en `comun.css`; si no, los navegadores pueden seguir enseñando la versión anterior.
- **Precio orientativo**: «Webs desde 39 €/mes» tras los servicios de la portada, con letra pequeña (orientativo, IVA no incluido,
  puede variar en ofertas promocionales y acuerdos con empresas colaboradoras). No nombrar colaboradores en la web.
- **Singladura** está en prueba con invitación: en la web no se ofrece «Probar», sino «Apúntate a la lista de espera» (`/singladura/#apuntate`).
  La lista de espera propia de Singladura rechaza peticiones de otros orígenes a propósito, por eso el apunte llega por correo.
- **Dónde**: «Desde la Sierra de Huelva · para toda España» (contacto, pie y datos para Google).
- **Fuentes**: se sirven desde `/fuentes` (`fuentes/fuentes.css`), sin Google Fonts. No añadir fuentes externas.
- **Imagen de Astillero Software** en todo: rojo lacre, tinta azul marino, cuadrícula de plano. Firmar siempre como Astillero Software, nunca con nombres personales.
- Nada de datos personales de usuarios: las apps no ven la información de nadie, y la web tampoco debe recogerla salvo en el formulario.

## Ramas
- `main`: lo publicado. Es la única rama; los cambios grandes van en una rama propia que se borra al fusionarla.

## Comprobaciones
- Observatory: el repositorio `astillerosoftware/cuaderna` tiene el workflow **«Comprobar web»** (`comprobar-web.yml`), que pasa
  Mozilla Observatory a astillerosoftware.es y a cuaderna.astillerosoftware.es, y lista qué pruebas fallan. Lanzarlo tras cambios de seguridad.
  Nota actual: A+ (105). La única prueba que resta es SRI (−5) por el script de Cloudflare Web Analytics sin `integrity`:
  se deja así a propósito para no fijar una versión del script que Cloudflare pueda retirar.
- Commits en español, describiendo el cambio para una persona no técnica.

<!-- astillero:trabajo-en-equipo v1 · bloque común: se edita en astillero-portal/docs/TRABAJO_EN_EQUIPO.md y se copia igual en todos los repositorios -->
## Trabajo en equipo (común a todos los proyectos de Astillero)
En Astillero trabajan varias personas con Claude y **cada una tiene sus propios chats: Claude no ve los de otra persona**. Lo único compartido es este repositorio de `astillerosoftware` en GitHub y la cuenta de Cloudflare de Astillero. **Lo que no está en GitHub, para el otro no existe.**

**Al empezar cada sesión, antes de tocar nada:**
1. Trae lo último (`git fetch --all --prune`) y parte de la versión más nueva de `main`.
2. Dile a la persona qué ramas hay sin juntar en `main` (de quién es el último cambio y de cuándo) y si hay pull requests abiertos.
3. Si hay trabajo de otra persona sin juntar que toque lo mismo, **avisa y pregunta antes de seguir**.

**Mientras se trabaja:**
- Nunca directamente sobre `main`: una rama con el nombre de quien trabaja y el tema (`borja-buscador`, `jose-carta`). Si no sabes quién es, pregúntalo una vez.
- Nada en carpetas sueltas del ordenador ni publicado a mano en Cloudflare (`wrangler deploy` desde el equipo): se publica al juntar en `main`.
- Ni repositorios ni webs de Cloudflare en cuentas personales.

**Al acabar cada encargo, y siempre que la persona diga que lo deja (aunque esté a medias):**
1. Commit y push de la rama a GitHub.
2. Si está terminado, pull request contra `main`.
3. Dale el enlace de la rama o del pull request con una línea de lo hecho, para que lo pase al otro por WhatsApp.
<!-- /astillero:trabajo-en-equipo -->
