<div align="center">

<img src="docs/media/banner-es.png" alt="Claqueta: tu app, explicada en video" width="100%">

[![Pruebas](https://github.com/D13G0ARJ/claqueta/actions/workflows/tests.yml/badge.svg)](https://github.com/D13G0ARJ/claqueta/actions/workflows/tests.yml)
![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-11151f)
![Licencia MIT](https://img.shields.io/badge/licencia-MIT-11151f)

**Español** · [English](README.en.md)

</div>

Claqueta es una skill para [Claude Code](https://claude.com/claude-code) que hace videos narrados de tu aplicación web. Abre tu app de verdad, la recorre sola, señala lo que va explicando y te entrega un MP4 con voz y subtítulos.

Sirve para presentar un proyecto, enseñar a usarlo o explicar una función nueva. Y cuando tu app cambia, no vuelves a grabar a mano: ejecutas el guion otra vez.

<div align="center">
<img src="docs/media/demo-es.gif" alt="El cursor pulsa Regar y un marco verde señala el riego anotado en el historial" width="820">

[Ver el ejemplo completo con sonido](docs/media/brote-es.mp4)
</div>

## Qué obtienes

| | |
| --- | --- |
| **Un cursor que se ve** | Viaja hasta cada botón y deja una onda al pulsar. |
| **Marcos que siguen a la voz** | Lo que se nombra se rodea justo en ese momento. |
| **Voz natural** | Voces neuronales en decenas de idiomas, sin clave de API. |
| **Un video, varios idiomas** | La grabación se escribe una vez; cambia solo el guion. |
| **Listo para compartir** | 1080p, una copia ligera en 720p y subtítulos `.srt`. |
| **Control de calidad** | Una hoja de contacto con un fotograma por cada momento clave. |

<table>
<tr>
<td width="50%"><img src="docs/media/es-1.png" alt="Marco azul alrededor de la lista de plantas"><br><b>Azul:</b> mira esto</td>
<td width="50%"><img src="docs/media/es-2.png" alt="Marco ámbar alrededor de un aviso del formulario"><br><b>Ámbar:</b> ojo con esto</td>
</tr>
<tr>
<td><img src="docs/media/es-3.png" alt="Marco verde sobre el historial, con el resto oscurecido"><br><b>Verde:</b> así queda</td>
<td><img src="docs/media/es-4.png" alt="Tarjeta de cierre con tres puntos"><br><b>Tarjetas</b> de portada y cierre, incluidas</td>
</tr>
</table>

## Instalación

**1. Agrega la skill** desde Claude Code:

```
/plugin marketplace add D13G0ARJ/claqueta
/plugin install claqueta@claqueta
```

**2. Instala lo que usa por debajo:**

```bash
pip install playwright edge-tts
python -m playwright install chromium
```

Y [ffmpeg](https://ffmpeg.org/download.html): `winget install ffmpeg` en Windows, `brew install ffmpeg` en macOS o `sudo apt install ffmpeg` en Linux.

<details>
<summary>Instalar sin plugin</summary>

Copia la carpeta [skills/claqueta](skills/claqueta) dentro de `~/.claude/skills/`.

</details>

## Úsala

Con tu app funcionando, pídeselo a Claude Code en el proyecto:

> Hazme un video de dos minutos para presentar este proyecto. La app corre en http://localhost:3000.

Claude revisa tu código, te propone el guion para que lo apruebes, graba, monta y revisa el resultado contigo. Otras ideas:

> Haz una serie de tres videos para enseñar a usar el panel a alguien que empieza hoy.

> Cambié el formulario de registro. Vuelve a grabar el video 2.

> Haz la versión en inglés de este video.

## Cómo funciona

```mermaid
flowchart LR
  A[Guion] -->|voz| B[Narración con el<br>segundo de cada palabra]
  B -->|graba| C[Tu app, manejada<br>por Playwright]
  C -->|monta| D[MP4 con voz<br>y subtítulos]
  D -->|revisa| E[Hoja de<br>contacto]
```

La voz se genera primero y manda sobre todo lo demás. En el guion marcas un momento entre llaves:

```json
{ "id": "03_new", "text": "Para agregar una, pulsa {button}Nueva planta." }
```

y en la grabación dices qué ocurre cuando la voz llega ahí:

```python
with s.scene("03_new"):
    s.cue("button")          # espera a que la voz diga «Nueva planta»
    s.click("#new-plant")
```

También puedes usarla sin Claude Code, desde la terminal:

```bash
git clone https://github.com/D13G0ARJ/claqueta && cd claqueta
python skills/claqueta/scripts/claqueta.py doctor
python skills/claqueta/scripts/claqueta.py all examples/brote/video --lang es
```

Todo lo demás está en la [guía completa](skills/claqueta/references/guide.es.md).

## Qué hay en el repositorio

```
skills/claqueta/
  SKILL.md          instrucciones para Claude
  references/       guía completa, en español y en inglés
  scripts/          el motor: voz, grabación, montaje y revisión
  assets/template/  punto de partida para un video nuevo
examples/brote/     una app inventada y su video en dos idiomas
tests/              pruebas de la sincronización
```

## Antes de grabar

- **Usa datos inventados.** Graba contra una copia de prueba, nunca con información real de clientes o usuarios.
- **El texto de la narración sale de tu equipo.** `edge-tts` lo envía al servicio de voz en línea de Microsoft. Es una herramienta no oficial: revisa sus condiciones si el uso es comercial. El video de tu app se graba y se monta en tu computadora.
- **Solo aplicaciones web.** No graba programas de escritorio, ni descargas, ni ventanas del sistema.

## Contribuir

Los reportes y las mejoras son bienvenidos. Si algo falla al grabar, adjunta la salida del comando y `failed.png`, sin datos privados. Antes de enviar un cambio, ejecuta `pytest`.

## Licencia

[MIT](LICENSE). Los videos que hagas son tuyos.
