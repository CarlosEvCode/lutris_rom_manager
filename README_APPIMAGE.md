# Lutris ROM Manager - AppImage

Gestiona tus ROMs en Lutris con metadatos automáticos de SteamGridDB.

## ✨ Características

- **7 Plataformas Soportadas:**
  - Nintendo 3DS
  - PlayStation 1
  - PlayStation 2
  - MAME Arcade
  - Nintendo Wii U
  - Nintendo Wii
  - Nintendo GameCube

- **Metadatos Automáticos:**
  - Covers/Carátulas
  - Banners
  - Iconos
  - Nombres correctos de juegos

- **Interfaz Gráfica:**
  - Tema oscuro moderno
  - Progreso en tiempo real
  - Configuración simple

- **Scanner MAME:**
  - Detecta nombres reales de juegos MAME
  - Compatible con MAME AppImage

## 🚀 Usar AppImage

### Opción 1: Descargar Release (Recomendado)

1. Descarga `Lutris-ROM-Manager-1.0.0.AppImage`
2. Dale permisos de ejecución:
   ```bash
   chmod +x Lutris-ROM-Manager-1.0.0.AppImage
   ```
3. Ejecuta:
   ```bash
   ./Lutris-ROM-Manager-1.0.0.AppImage
   ```

### Opción 2: Construir desde código

```bash
cd lutris_rom_manager
./build_simple.sh
```

Esto creará `Lutris-ROM-Manager-1.0.0.AppImage` listo para usar.

## 📦 Construcción del AppImage

### Método Simple (Recomendado)

```bash
chmod +x build_simple.sh
./build_simple.sh
```

**Ventajas:**
- No requiere dependencias complejas
- Rápido (< 1 minuto)
- Las dependencias Python se instalan automáticamente

### Método Completo

```bash
# Instalar appimage-builder
pip3 install --user appimage-builder

# Construir
chmod +x build_appimage.sh
./build_appimage.sh
```

**Ventajas:**
- AppImage completamente autocontenido
- Incluye todas las bibliotecas

Ver [EMPAQUETADO.md](EMPAQUETADO.md) para detalles completos.

## 📋 Requisitos del Sistema

- **Sistema Operativo:** Linux (cualquier distribución moderna)
- **Python:** 3.6 o superior
- **Lutris:** Instalado (Flatpak o Nativo)
- **Internet:** Para descargar metadatos

### Distribuciones Probadas

- ✅ Ubuntu 20.04+
- ✅ Debian 10+
- ✅ Fedora 30+
- ✅ Arch Linux
- ✅ Linux Mint 20+
- ✅ Pop!_OS 20.04+

## 🎮 Uso

1. **Primera vez:**
   - Ejecuta la aplicación
   - Configura tu API Key de SteamGridDB
   - Selecciona instalación de Lutris (Flatpak/Nativo)

2. **Agregar ROMs:**
   - Selecciona plataforma
   - Elige carpeta de ROMs
   - Click en "Proceso Completo" o "Inyectar + Metadatos"

3. **Resultado:**
   - Juegos aparecen en Lutris
   - Con covers, banners e iconos
   - Nombres correctos

## 🔑 API Key de SteamGridDB

1. Visita: https://www.steamgriddb.com/profile/preferences/api
2. Crea una cuenta (gratis)
3. Genera tu API Key
4. Cópiala en la configuración de la app

## �� Estructura de Carpetas

```
Tu Sistema/
├── ROMs/
│   ├── 3ds/
│   ├── ps1/
│   ├── ps2/
│   ├── mame/
│   ├── wiiu/
│   ├── wii/
│   └── gamecube/
└── Lutris (detectado automáticamente)
    ├── Flatpak: ~/.var/app/net.lutris.Lutris/
    └── Nativo: ~/.config/lutris/
```

## 🛠️ Características Especiales

### Scanner MAME

Para MAME, puedes activar el scanner que lee los nombres reales desde el AppImage:

1. Activa "Usar Scanner MAME"
2. Selecciona tu MAME AppImage
3. El scanner detectará nombres reales (ej: "mslug" → "Metal Slug")

### Múltiples Extensiones

Cada plataforma soporta múltiples formatos:
- **3DS:** .3ds, .cia
- **PS1:** .bin, .cue, .img, .iso
- **PS2:** .iso
- **MAME:** .zip
- **Wii U:** .wud, .wux, .wua
- **Wii:** .iso, .wbfs, .rvz
- **GameCube:** .iso, .gcm, .rvz

## 🐛 Solución de Problemas

### AppImage no ejecuta
```bash
chmod +x Lutris-ROM-Manager-*.AppImage
```

### Falta Tkinter
```bash
sudo apt install python3-tk
```

### No detecta Lutris
- Verifica que Lutris esté instalado
- Usa el selector de instalación en configuración

### Metadatos no se descargan
- Verifica tu API Key
- Asegúrate de tener internet
- Para re-descargar, elimina los archivos en `~/.local/share/lutris/`

## 📝 Desarrollo

### Arquitectura Modular

El proyecto usa una arquitectura modular con:
- `platforms/`: Cada plataforma en su módulo
- `core/`: Lógica común (injector, metadata, config)
- `gui/`: Interfaz CustomTkinter

Ver [ARQUITECTURA_MODULAR.md](ARQUITECTURA_MODULAR.md) para detalles.

### Agregar Nueva Plataforma

1. Crea `platforms/nueva_plataforma/`
2. Implementa `Platform`, `Injector`, `MetadataDownloader`
3. Registra en `platforms/registry.py`

## 📄 Licencia

MIT License - Libre para usar y modificar

## 🤝 Contribuciones

Reporta bugs o sugerencias en GitHub Issues.

## 🙏 Créditos

- **SteamGridDB:** API de metadatos
- **Lutris:** Plataforma de gaming
- **CustomTkinter:** UI moderna
- **Python PIL:** Procesamiento de imágenes

---

**Versión:** 1.0.0  
**Autor:** Carlos  
**Fecha:** Diciembre 2025
