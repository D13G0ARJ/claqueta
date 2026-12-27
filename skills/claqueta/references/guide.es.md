# Guía de Claqueta

[English](guide.en.md)

1. [Cómo funciona](#1-cómo-funciona)
2. [La carpeta de un video](#2-la-carpeta-de-un-video)
3. [Escribir el guion](#3-escribir-el-guion)
4. [Grabar: todo lo que sabe hacer `s`](#4-grabar-todo-lo-que-sabe-hacer-s)
5. [Datos seguros](#5-datos-seguros)
6. [Series](#6-series)
7. [Revisar antes de entregar](#7-revisar-antes-de-entregar)
8. [Tropiezos comunes](#8-tropiezos-comunes)

## 1. Cómo funciona

| Paso | Lee | Escribe |
| --- | --- | --- |
| `voice` | `script.<idioma>.json` | un mp3 por escena y el segundo de cada palabra (`voice.json`) |
| `record` | `record.py`, `voice.json` | la cinta (`raw.webm`) y qué pasó en cada momento (`timeline.json`) |
| `render` | cinta, voces y tiempos | MP4 en 1080p, copia ligera en 720p y subtítulos `.srt` |
| `check` | el video final | `contact-sheet.png` y avisos |

**La narración manda.** Cada escena dura lo que dura su voz y cada acción espera
su palabra. Si cambias una frase, todo se vuelve a sincronizar.

**La claqueta.** Antes de la primera escena, la página da un destello. `render`
lo busca en la cinta para alinearla con el reloj y después lo recorta.

## 2. La carpeta de un video

```
1-primeros-pasos/
  script.es.json     lo que se dice, las tarjetas y las etiquetas
  script.en.json     opcional: el mismo video en otro idioma
  record.py          lo que se hace en pantalla
  out/es/            todo lo generado (no lo subas al repositorio)
```

Campos del guion:

| Campo | Para qué |
| --- | --- |
| `lang`, `locale` | idioma del video y del navegador |
| `title` | nombre del archivo final |
| `voice`, `rate` | cualquier voz de `edge-tts --list-voices`; `-4%` es un poco más lento |
| `base_url` | dónde corre la app, por ejemplo `http://localhost:8000` |
| `serve` | en lugar de `base_url`: una carpeta estática que Claqueta sirve sola |
| `device` | `"mobile"` graba un teléfono de 390×844, centrado en el lienzo de 1080p |
| `accent` | color de las tarjetas |
| `subtitles` | `false` para dejarlos solo en el `.srt` |
| `cards` | `kicker`, `title`, `text` y `points` de cada tarjeta |
| `labels` | textos de los marcos, por clave |
| `scenes` | lista de `id` + `text` con `{marcas}` |

Puedes agregar campos propios, como lo que se escribe en cada idioma, y leerlos
con `s.project.script["mi_campo"]`.

## 3. Escribir el guion

- Habla como un compañero que explica, no como un manual.
- Una idea por escena. Si pasa de 20 segundos, pártela.
- Nombra los botones **tal como se leen**: «pulsa Guardar borrador», no «guárdalo».
- Di el porqué: «pon la fecha, porque de ella dependen los recordatorios».
- No prometas nada que no se vea en pantalla.
- Pon la marca justo antes de la palabra que nombra la cosa.
- Deja palabras entre dos marcas. Un clic tarda cerca de 1,4 segundos y escribir
  un nombre corto, unos 2.
- Cierra con dos a cuatro puntos que la gente pueda aplicar.

## 4. Grabar: todo lo que sabe hacer `s`

`record.py` tiene una sola función, `record(s)`. Las cosas se buscan por CSS,
por el texto que se lee, o por ambos.

| Llamada | Qué hace |
| --- | --- |
| `s.card("intro", scene="01_intro")` | tarjeta a pantalla completa mientras se narra su escena |
| `with s.scene("02_x"):` | empieza la narración; al salir espera a que termine y quita los marcos |
| `s.cue("nombre")` | espera a que la voz llegue a `{nombre}` |
| `s.goto("/ruta", wait="#lista")` | abre una página y espera algo; la carga se recorta |
| `s.click("#guardar")` | viaja y hace clic |
| `s.point(text="Total")` | lleva el cursor sin hacer clic |
| `s.type("Ana", "#nombre", replace=True)` | escribe a ritmo humano; `replace` sobrescribe |
| `s.select("#pais", "ES")` | lista desplegable nativa, abierta para que se vea |
| `s.mark("#total", label="total", number=1)` | marco con etiqueta |
| `s.clear()` | quita los marcos |
| `s.wait(text="Guardado")` | espera algo visible |
| `with s.skip():` | lo que pase dentro se recorta del video |
| `s.pause(0.5)` | segundos |
| `s.page` | la página de Playwright, para todo lo demás |

Opciones para buscar: `nth=1`, el segundo; `up=2` sube dos niveles, para rodear
una tarjeta entera y no solo su título; `within="#lateral"` o
`within={"css": ".tarjeta", "text": "Ana"}` busca solo ahí dentro.

Opciones de `mark`: `color=s.LOOK | s.RESULT | s.WARN | s.WRONG`, `dim=True`
oscurece el resto (guárdalo para el momento más importante) y `pad=6`.

**Iniciar sesión fuera de cámara**

```python
with s.skip():
    s.page.goto(s.base + "/login")
    s.page.fill("#email", os.environ["DEMO_EMAIL"])
    s.page.fill("#password", os.environ["DEMO_PASSWORD"])
    s.page.click("button[type=submit]")
    s.wait(text="Bienvenido")
```

Las credenciales van en variables de entorno, nunca en el guion.

**Algo lento entre dos acciones**

```python
s.click("#generar")
with s.skip():
    s.wait(text="Informe listo", timeout=60)
```

Un corte dentro de una escena también pausa el reloj de la narración. La voz
sigue alineada.

## 5. Datos seguros

Un video llega más lejos de lo que esperas y no se puede recoger.

- Graba contra una **copia desechable**, nunca contra producción.
- Inventa personas, empresas, correos (`@example.com`) y montos.
- Todo script que anonimice datos debe **detenerse si la base no es la copia**.
- Prepara un script que cree el escenario y otro que lo reinicie.
- Fija las fechas del escenario, para que otra toma se vea igual.
- Mira también las esquinas: el usuario con sesión abierta, las notificaciones,
  la URL de un enlace.

## 6. Series

```
videos/
  GUIONES.md         todos los guiones, para aprobarlos antes de grabar
  1-primeros-pasos/  script.es.json  record.py
  2-invitar-gente/   script.es.json  record.py
```

La misma voz, los mismos colores y el mismo acento en todos. El `kicker` dice
dónde vas («Video 2 de 5») y la tarjeta de cierre anuncia el siguiente. Lo común
(inicio de sesión, escenario) puede vivir en un módulo junto a las carpetas.

## 7. Revisar antes de entregar

Abre `contact-sheet.png` y ve marca por marca:

- [ ] La pantalla muestra lo que dice el subtítulo.
- [ ] El cursor se ve y está junto a lo que se nombra.
- [ ] Los marcos rodean lo correcto y no tapan lo importante.
- [ ] No hay datos reales en ninguna parte.
- [ ] Las tarjetas están completas y sin erratas.

Después mira el video entero una vez, con sonido. A veces los nombres y las
siglas se pronuncian mal: escríbelos en el guion como suenan.

## 8. Tropiezos comunes

1. **Narrar lo que no existe.** El botón estaba en el código, pero desactivado.
   Revisa la app funcionando antes de escribir.
2. **Texto transformado por CSS.** Con `text-transform: uppercase`, el texto
   visible está en mayúsculas: búscalo en mayúsculas.
3. **Ventanas emergentes y recorridos guiados.** Lo tapan todo y se tragan los
   clics. Ciérralos dentro de `s.skip()` o deja su marca en `localStorage`.
4. **Frameworks reactivos.** Tras guardar, los formularios se vacían solos.
   Espera a ver el resultado antes de la siguiente acción.
5. **La navegación de una SPA no dispara `load`.** Espera algo que solo tenga la
   página nueva.
6. **Componentes que parecen nativos y no lo son.** Inspecciona el DOM real: una
   «casilla» puede ser un `<div>`.
7. **Botones que alternan.** Si ya está activo, tu clic lo apaga. Mira antes su
   `aria-pressed` o `aria-checked`.
8. **Menús que se cierran solos** cuando la app se refresca. Nárralos en una
   escena corta o detén el refresco en el entorno de prueba.
9. **Descargas, impresión y pantalla completa no se graban.** Enmarca el botón y
   nómbralo, pero no lo pulses.
10. **Los servidores de desarrollo arrancan lentos.** Abre cada página una vez
    antes de grabar.
11. **Teléfono y escritorio en el mismo video.** El lienzo se fija al empezar a
    grabar: haz dos videos y únelos.
