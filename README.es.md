<p align="center">
  <img width="180" alt="Icono de HoryNotes" src="assets/HoryNotes-Icon-512.png" />
</p>

<h1 align="center">¡Bienvenido a HoryNotes!</h1>
<br>

<p align="center">
  <a href="https://github.com/horizzon3507/HoryNotes/releases">
    <img src="https://img.shields.io/github/downloads/horizzon3507/HoryNotes/total?style=for-the-badge&color=red"/>
  </a>
  <a href="https://github.com/horizzon3507/HoryNotes/releases/latest">
    <img src="https://img.shields.io/github/downloads/horizzon3507/HoryNotes/latest/total?style=for-the-badge"/>
  </a>
</p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.pt-BR.md">Português</a> · <b>Español</b>
</p>

<p align="center">
  Versión actual: <code>0.6</code>
</p>

HoryNotes es una nota rápida flotante para Linux y Windows. Vive en tu escritorio como una burbuja redonda `✦`, abre un editor oscuro y compacto con un clic y guarda cada nota de partida en un historial local que puedes exportar como `.txt`, `.hn` o un único `.zip`. En la misma ventana también están la guía de tareas de Among Us y un visor de líneas de tiempo de escritura `.hn`.

Pide al compositor quedarse siempre arriba, se fija sobre juegos en pantalla completa en Hyprland y habla inglés, portugués y español de fábrica.

# 💡 Cómo Instalar:

Abre una terminal y pega una línea. El instalador descarga la app, crea un entorno Python privado, instala los iconos y añade un lanzador. Ejecútalo de nuevo para actualizar.

**Linux**
```bash
curl -fsSL https://raw.githubusercontent.com/horizzon3507/HoryNotes/main/install.sh | bash
```

**Windows, PowerShell**
```powershell
irm https://raw.githubusercontent.com/horizzon3507/HoryNotes/main/install.ps1 | iex
```

El instalador de Windows busca Python 3 y lo instala automáticamente con `winget` o el instalador oficial cuando falta. Crea accesos directos en el menú Inicio y en el Escritorio.

| Opción | Linux, antes de la línea | Windows, antes de la línea |
| --- | --- | --- |
| Elegir la carpeta de instalación | `HORYNOTES_INSTALL_DIR="$HOME/.local/share/horynotes"` | `$env:HORYNOTES_INSTALL_DIR = "C:\path\HoryNotes"` |
| Elegir otra rama | `HORYNOTES_BRANCH="main"` | `$env:HORYNOTES_BRANCH = "main"` |

### A mano
- Instala Python 3.10 o más nuevo y PyQt6.
- Clona el repositorio y ejecuta la app desde la carpeta.

**Linux**
```bash
./run.sh
```
o directamente:
```bash
python3 horyhours_notes.py
```
La app se cierra con `Ctrl+C` cuando se inicia con `./run.sh`.

**Windows**
```bat
run.bat
```
o directamente:
```bat
py -3 horyhours_notes.py
```

### Dependencias
Si PyQt6 aún no está instalado:

**Linux**
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python horyhours_notes.py
```

**Windows**
```bat
py -3 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
run.bat
```

`requirements.txt` instala `PyQt6>=6.6` en todas las plataformas y añade `python-xlib>=0.33` en Linux.

# ✅ Compatibilidad

| Plataforma | Estado |
| --- | --- |
| Linux, X11 y XWayland | ✅ Probado. Siempre arriba, arrastre, redimensionado y atajo global funcionan |
| Hyprland | ✅ Probado. Fija la ventana y la sube sobre juegos en pantalla completa con `hyprctl` |
| Linux, Wayland nativo | 🟡 Compatible con `HORYHOURS_NATIVE_WAYLAND=1`. Siempre arriba y el atajo global dependen del compositor |
| Windows 10 y 11 | ✅ Probado. Instalador PowerShell, accesos directos y exports nativos con `CRLF` |
| macOS | ❌ No compatible |

En sesiones Wayland con XWayland disponible, HoryNotes usa XWayland automáticamente para que funcionen siempre arriba, el arrastre de la burbuja y el atajo global. Para volver al backend Wayland nativo:

```bash
HORYHOURS_NATIVE_WAYLAND=1 ./run.sh
```

# 🎮 Funciones (v0.6):

## <b>🪟 Nota y ventana:</b>
- Una burbuja `✦` que se arrastra por cualquier parte de la pantalla y se abre en un editor oscuro y compacto.
- Haz clic en la burbuja, pulsa `Enter` o `Space` con ella enfocada, o usa `Ctrl+Shift+Space` para abrir y cerrar la nota.
- La ventana pide quedarse siempre arriba y recuerda su última posición y tamaño.
- En Hyprland se fija y se sube sobre juegos en pantalla completa, incluido Among Us, y enfoca al instante cuando el puntero pasa sobre la burbuja o el panel.
- Animación suave al abrir, contraer y cambiar de vista. Usa `HORYHOURS_REDUCED_MOTION=1` o desactiva las animaciones en GNOME para que toda transición sea instantánea.
- Redimensiona la nota arrastrando el tirador inferior derecho o con las flechas cuando el tirador tiene el foco.
- `Ctrl+Alt+Shift+H` o tres clics en el título `HoryNotes` alternan la app en el `Alt+Tab`.

## <b>📝 Escritura y archivado:</b>
- La nota actual se guarda localmente mientras escribes, sin servidor, cuenta ni telemetría.
- `Listo` archiva la nota como una partida, empieza otra y enciende el anillo verde de la burbuja mientras hay una nota en curso.
- El historial guarda todas las notas archivadas sin límite. Carga en páginas de 40 con `Cargar más`.
- Exporta una partida como `.txt` o `.hn`, o todas las partidas en un único `.zip` con ambos formatos.
- Eliminar una partida pide confirmación antes.
- El visor `.hn` integrado reproduce la línea de tiempo de escritura con ▶/⏸, velocidad de `0.25×` a `16×` y una barra de progreso que puedes arrastrar.
- Usa `☰ → Abrir .hn...` para inspeccionar un archivo `.hn` exportado. Los archivos en el formato antiguo se abren como texto de solo lectura.
- Las fechas y los nombres de archivos exportados siguen el idioma seleccionado.

## <b>✅ Guía de tareas:</b>
- Una referencia rápida para todos los mapas: The Skeld, MIRA HQ, Polus, The Airship y The Fungle.
- En The Skeld, alterna entre tareas por categoría y por sala.
- Nombres de tareas, salas, categorías y avisos de tareas visuales están traducidos en inglés, portugués y español.

## <b>🌍 Idiomas:</b>
- Inglés, portugués y español son de primera clase: etiquetas de ventana, menús, diálogos, consejos, nombres de accesibilidad, guías de tareas y formatos de fecha.
- Elige el idioma en `☰ → Idioma`. La elección se guarda y se aplica al instante, sin reiniciar.
- En el primer arranque HoryNotes usa el idioma del sistema cuando es inglés, portugués o español, y si no, cae al inglés.

## <b>🪟 Un solo menú:</b>
- El `☰` reúne `Historial de partidas`, `Tareas`, `Abrir .hn...` y el submenú `Idioma`.
- El menú funciona con ratón y teclado: `Tab` llega al botón, `Space` lo abre, las flechas navegan y `Enter` activa.

## <b>🔒 Privacidad:</b>
- Notas, historial y ajustes viven solo en el almacenamiento local de Qt (`QSettings`).
- Sin cuenta, sin nube, sin peticiones de red en tiempo de ejecución.

# 🎛️ Controles

| Control | Acción |
| --- | --- |
| Clic en la burbuja `✦` | Abrir la nota |
| Arrastrar la burbuja `✦` | Mover la ventana |
| `Enter` o `Space` con la burbuja enfocada | Abrir la nota |
| `Listo` | Archivar la nota actual y empezar otra partida |
| `☰` | Abrir el menú de historial, tareas, archivo `.hn` e idioma |
| `—` | Contraer de vuelta a la burbuja |
| `×` | Salir desde la vista de notas |
| `←` | Volver a las notas desde historial, tareas o el visor `.hn` |
| `Esc` | Volver a las notas o contraer la nota |
| Tirador inferior derecho | Redimensionar con el puntero, o con las flechas cuando tiene el foco |
| `Ctrl+Shift+Space` | Abrir o cerrar la nota globalmente en X11/XWayland; en Wayland nativo y Windows mientras HoryNotes tiene el foco |
| `Ctrl+Alt+Shift+H` | Alternar la app en el `Alt+Tab` |
| Tres clics en `HoryNotes` | El mismo `Alt+Tab` sin el atajo |

# 📦 El formato `.hn`

El `.hn` es un texto UTF-8 portátil sin dependencia de plataforma. Los exports usan saltos de línea `LF` en Linux y `CRLF` en Windows.

- `format: "horynotes.hn"`, `version: 3`.
- El documento guarda una línea de tiempo compacta de operaciones de edición (`t`, `pos`, `remove`, `insert`), además de `initialText`, `finalText`, `startedAt`, `savedAt` y `duration`.
- El visor reconstruye el texto poco a poco durante la reproducción y el arrastre de la barra.
- Los archivos v2 de instantáneas y el formato antiguo basado en líneas siguen abriéndose.

# 🎨 Identidad visual

La marca vive en [`assets/`](assets/):

| Archivo | Uso |
| --- | --- |
| [`HoryNotes-Lockup.svg`](assets/HoryNotes-Lockup.svg) | Marca + wordmark `HORY NOTES` (1244×394) |
| [`HoryNotes-Logo.svg`](assets/HoryNotes-Logo.svg) | Solo la marca: hexágono + estrella (356×394) |
| [`HoryNotes-Wordmark.svg`](assets/HoryNotes-Wordmark.svg) | Solo el texto `HORY NOTES` (850×326) |
| [`HoryNotes-Icon.svg`](assets/HoryNotes-Icon.svg) | Icono cuadrado (434×434) para avatares |
| [`HoryNotes-Icon.ico`](assets/HoryNotes-Icon.ico) | Icono 256×256 para accesos directos de Windows |
| [`HoryNotes-Identity-Preview.png`](assets/HoryNotes-Identity-Preview.png) | Vista previa de las cuatro variaciones |

Hexágono, estrella y wordmark usan khaki `#A99A7A`, en la misma familia visual que HoryTools. Los exports PNG transparentes de 2400 px acompañan a la marca, el lockup y el wordmark; `HoryNotes-Icon-512.png` es la versión cuadrada de 512 px.

Para regenerar los assets: `python3 assets/generate-horynotes-logo.py`. El generador reutiliza el módulo del generador de HoryTools para que el hexágono y `HORY` sean idénticos byte a byte a los de HoryTools — por eso espera esa carpeta en `../assets/` relativa a `HoryTools/`. Los SVG ya están en el repositorio; el generador solo hace falta cuando algo cambia.

# 🛠️ Desarrollo

Ejecuta una comprobación rápida de arranque sin dejar la ventana abierta:

```bash
python3 horyhours_notes.py --smoke-test
```

Variables de entorno útiles:

| Variable | Efecto |
| --- | --- |
| `HORYHOURS_REDUCED_MOTION=1` | Salta las animaciones de abrir, contraer y cambiar de vista |
| `HORYHOURS_NATIVE_WAYLAND=1` | Mantiene el backend Wayland nativo de Qt en lugar de XWayland |

Toda la app es un solo archivo, `horyhours_notes.py`. Los textos de la interfaz y los tres catálogos de la guía de tareas viven al principio de ese archivo, en `_UI_STRINGS` y `TASK_TEXT`.

# 📄 Licencia

Este proyecto está licenciado bajo la Licencia Apache, Versión 2.0. Consulta el archivo [LICENSE](LICENSE) para los detalles.
