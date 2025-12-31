# 🎮 Lutris ROM Manager

**Aplicación gráfica moderna para gestionar tus ROMs en Lutris con un solo clic.**

Inyecta juegos de múltiples plataformas en Lutris y descarga automáticamente sus metadatos (covers, banners, iconos) desde SteamGridDB.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![CustomTkinter](https://img.shields.io/badge/CustomTkinter-5.2+-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

---

## ✨ Características

- 🎯 **Interfaz Gráfica Moderna** - Dark mode con tema azul usando CustomTkinter
- 🔍 **Detección Automática** - Detecta si Lutris es Nativo o Flatpak
- 🎮 **Múltiples Plataformas** - Soporta 3DS, PS1, PS2, MAME, Wii U (expandible)
- 🎨 **Metadatos Automáticos** - Descarga covers, banners e iconos desde SteamGridDB
- 💾 **Configuración Persistente** - Recuerda tu API key y últimas carpetas usadas
- ⚡ **Opciones Flexibles** - Inyecta ROMs, descarga metadatos, o ambos
- 🧹 **Limpieza Inteligente** - Opción para reemplazar juegos existentes
- 🎯 **MAME Avanzado** - Escaneo especial para nombres precisos de arcade

---

## 🚀 Instalación

### Requisitos

- Python 3.8 o superior
- Lutris instalado (Nativo o Flatpak)
- Cuenta en [SteamGridDB](https://www.steamgriddb.com) (API Key gratuita)

### Pasos

1. **Clona o descarga este repositorio**

```bash
cd ~/Descargas
# El proyecto ya está en: lutris_rom_manager/
```

2. **Instala las dependencias**

```bash
cd lutris_rom_manager
pip install -r requirements.txt
```

O si prefieres usar un entorno virtual:

```bash
cd lutris_rom_manager
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

3. **Ejecuta la aplicación**

```bash
python3 main.py
```

O dale permisos de ejecución:

```bash
chmod +x main.py
./main.py
```

---

## 📖 Uso

### 1️⃣ Configura tu API Key

1. Regístrate gratis en [SteamGridDB](https://www.steamgriddb.com)
2. Ve a [Preferences > API](https://www.steamgriddb.com/profile/preferences/api)
3. Genera tu API Key
4. Pégala en el campo "SteamGridDB API Key" y haz clic en **Guardar**

### 2️⃣ Selecciona tu Plataforma

Usa el dropdown para elegir:
- Nintendo 3DS (Citra)
- PlayStation 1 (DuckStation)
- PlayStation 2 (PCSX2)
- MAME (Arcade)
- Nintendo Wii U (Cemu)

### 3️⃣ Selecciona la Carpeta de ROMs

Haz clic en **📁 Buscar** y selecciona la carpeta donde tienes tus ROMs.

La aplicación recuerda la última carpeta usada para cada plataforma.

### 4️⃣ Elige la Acción

- **✅ Solo Inyectar ROMs** - Agrega los juegos a Lutris sin metadatos
- **🎨 Solo Descargar Metadatos** - Descarga imágenes para juegos ya existentes
- **🚀 Inyectar + Descargar Metadatos** - Proceso completo en una pasada

### 5️⃣ Opciones Adicionales

- **🧹 Limpiar juegos existentes** - Elimina todos los juegos del runner antes de inyectar (recomendado para evitar duplicados)

### 6️⃣ Opciones Especiales (MAME)

Si seleccionas MAME, puedes:
- ✅ Activar el **escaneo avanzado** usando el ejecutable MAME
- 📁 Especificar la ruta de tu `mame.AppImage` o ejecutable MAME

Esto permite detectar los nombres reales de los juegos arcade en lugar de usar solo el nombre del archivo.

---

## 🗂️ Plataformas Soportadas

| Plataforma | Runner | Extensiones | Notas |
|------------|--------|-------------|-------|
| Nintendo 3DS | `citra` | `.cci`, `.3ds` | |
| PlayStation 1 | `duckstation` | `.chd`, `.cue`, `.bin` | |
| PlayStation 2 | `pcsx2` | `.chd`, `.iso` | |
| MAME (Arcade) | `mame` | `.zip` | Soporte para escaneo avanzado |
| Nintendo Wii U | `cemu` | `.wud`, `.wux` | |

---

## 📁 Estructura del Proyecto

```
lutris_rom_manager/
├── main.py                      # Punto de entrada
├── requirements.txt             # Dependencias
├── README.md                    # Este archivo
│
├── core/                        # Lógica del negocio
│   ├── __init__.py
│   ├── config_manager.py        # Gestor de configuración
│   ├── lutris_detector.py       # Detección de Lutris
│   ├── platforms.py             # Configuración de plataformas
│   ├── rom_injector.py          # Inyección de ROMs
│   └── metadata_downloader.py   # Descarga de metadatos
│
└── gui/                         # Interfaz gráfica
    ├── __init__.py
    └── main_window.py           # Ventana principal
```

---

## ⚙️ Configuración

La configuración se guarda automáticamente en:

```
~/.config/lutris-visual-manager/config.json
```

Este archivo contiene:
- API Key de SteamGridDB
- Última instalación de Lutris usada (Nativo/Flatpak)
- Últimas carpetas de ROMs por plataforma
- Ruta del ejecutable MAME

**Nota:** Esta configuración es compatible con `lutris-visual-manager`.

---

## 🐛 Solución de Problemas

### Los juegos no aparecen en Lutris

1. **Cierra completamente Lutris** y vuelve a abrirlo
2. Verifica que la ruta de las ROMs sea correcta
3. Asegúrate de tener instalado el runner correspondiente en Lutris

### Los iconos no se muestran

Ejecuta estos comandos en la terminal:

```bash
# Actualizar cache de iconos
gtk-update-icon-cache -f -t ~/.local/share/icons/hicolor

# Limpiar cache de Lutris
rm -rf ~/.cache/lutris/coverart/*
```

### Error de API Key inválida

1. Verifica que tu API Key sea correcta
2. Comprueba tu conexión a internet
3. Asegúrate de tener una cuenta activa en SteamGridDB

### Error "No se detectó Lutris"

- Verifica que Lutris esté instalado
- La aplicación busca en:
  - `~/.local/share/lutris/pga.db` (Nativo)
  - `~/.var/app/net.lutris.Lutris/data/lutris/pga.db` (Flatpak)

---

## 🔄 Actualizar la Cache de Iconos

Después de descargar metadatos, es recomendable actualizar la cache del sistema:

```bash
# Para instalación Nativa
gtk-update-icon-cache -f -t ~/.local/share/icons/hicolor

# Para instalación Flatpak
gtk-update-icon-cache -f -t ~/.var/app/net.lutris.Lutris/data/icons/hicolor
```

---

## 🤝 Contribuir

¿Quieres agregar más plataformas? Edita [`core/platforms.py`](core/platforms.py):

```python
"nueva_plataforma": {
    "name": "Nombre Visible",
    "runner": "runner_lutris",
    "extensions": [".ext1", ".ext2"],
    "platform_name": "Nombre en DB",
    "default_folder": "~/Roms/plataforma/",
    "disable_runtime": True,
    "has_special_features": False
}
```

---

## ⚖️ Disclaimer Legal

**IMPORTANTE: Este software es una herramienta de gestión para archivos legalmente adquiridos.**

- ✅ **Uso Permitido**: Gestionar copias de respaldo legítimas de juegos que posees físicamente
- ✅ **Propósito**: Organizar tu biblioteca legal de juegos retro en Lutris
- ❌ **NO promueve ni facilita la piratería**: Esta herramienta NO distribuye ROMs ni juegos
- ⚠️ **Responsabilidad del usuario**: Es tu responsabilidad asegurar que tienes derecho legal a usar las ROMs

**Respecto a las ROMs:**
- La distribución y descarga de ROMs de juegos que no posees es ilegal en la mayoría de países
- Este software solo ORGANIZA archivos que ya existen en tu sistema
- Debes tener copias físicas originales de los juegos que gestionas
- Respeta las leyes de propiedad intelectual de tu país

**Sobre las APIs utilizadas:**
- SteamGridDB: API pública y gratuita para metadatos de juegos (requiere registro)
- Lutris: Software libre y de código abierto (licencia GPLv3)

El autor no se hace responsable del uso indebido de esta herramienta.

---

## 📝 Licencia

MIT License - Copyright (c) 2025 Carlos

Este proyecto es de código abierto. Ver [LICENSE](LICENSE) para más detalles.

**Dependencias:**
- CustomTkinter: MIT License
- Pillow: HPND License (permisiva)
- Python: PSF License

---

## 👤 Autor

**Carlos**

---

## 🙏 Agradecimientos

- [Lutris](https://lutris.net/) - El mejor gestor de juegos para Linux
- [SteamGridDB](https://www.steamgriddb.com/) - Base de datos de artwork de juegos
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) - Biblioteca de UI moderna para Python

---

## 📸 Screenshots

*(Agrega capturas de pantalla aquí cuando la aplicación esté lista)*

---

**¡Disfruta gestionando tus ROMs! 🎮✨**
