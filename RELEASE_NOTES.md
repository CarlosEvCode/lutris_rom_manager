# 🎮 L-ROM-Manager v1.0.2

## Nueva Versión con Mejoras de Conexión

Se han solucionado los problemas de bloqueo (error 403) con la API de SteamGridDB implementando un sistema de peticiones más robusto.

---

## ✨ Características Principales

- 🎯 **Interfaz Gráfica Moderna** - CustomTkinter con tema oscuro
- 🔍 **Detección Automática** - Detecta Lutris Nativo y Flatpak
- 🎮 **7 Plataformas Soportadas**:
  - Nintendo 3DS (Citra)
  - PlayStation 1 (DuckStation)
  - PlayStation 2 (PCSX2)
  - MAME Arcade (con scanner avanzado)
  - Nintendo Wii U (Cemu)
  - Nintendo Wii (Dolphin)
  - Nintendo GameCube (Dolphin)
- 🎨 **Metadatos Automáticos** - Descarga covers, banners e iconos desde SteamGridDB
- 💾 **Configuración Persistente** - Recuerda API key y carpetas
- 📦 **AppImage Portable** - Ejecuta desde cualquier ubicación

---

## 📥 Instalación

### Método 1: AppImage (Recomendado)

1. **Descarga** el archivo `L-ROM-Manager-1.0.0.AppImage`
2. **Dale permisos de ejecución**:
   ```bash
   chmod +x L-ROM-Manager-1.0.0.AppImage
   ```
3. **Ejecuta**:
   ```bash
   ./L-ROM-Manager-1.0.0.AppImage
   ```

### Método 2: Desde código fuente

```bash
git clone https://github.com/TU_USUARIO/l-rom-manager.git
cd l-rom-manager
pip install -r requirements.txt
python3 main.py
```

---

## 🔧 Requisitos del Sistema

### Para AppImage:
- ✅ Python 3.8+ (preinstalado en mayoría de distros)
- ✅ `python3-tk` - Para interfaz gráfica
- ✅ `python3-pil` - Para manejo de imágenes
- ✅ Lutris instalado (Nativo o Flatpak)

**Instalar dependencias del sistema:**

```bash
# Ubuntu/Debian
sudo apt install python3-tk python3-pil

# Fedora
sudo dnf install python3-tkinter python3-pillow

# Arch
sudo pacman -S tk python-pillow
```

### Para código fuente:
Además de lo anterior:
```bash
pip install -r requirements.txt
```

---

## 🚀 Inicio Rápido

1. **Obtén tu API Key**:
   - Regístrate gratis en [SteamGridDB](https://www.steamgriddb.com)
   - Ve a [Preferences > API](https://www.steamgriddb.com/profile/preferences/api)
   - Copia tu API Key

2. **Ejecuta la aplicación**:
   ```bash
   ./Lutris-ROM-Manager-1.0.0.AppImage
   ```

3. **Configura**:
   - Pega tu API Key y guarda
   - Selecciona la plataforma
   - Elige la carpeta de ROMs
   - Inyecta y disfruta

---

## 🔒 Verificación de Integridad

**SHA256 Checksum:**
```
01286530612667c2bdbed5b716a22ee752f07180c646f49a6fb0c4b5ab4f3912
```

Para verificar el archivo descargado:
```bash
sha256sum Lutris-ROM-Manager-1.0.0.AppImage
# Debe coincidir con el checksum de arriba

# O usando el archivo .sha256:
sha256sum -c Lutris-ROM-Manager-1.0.0.AppImage.sha256
```

---

## ⚖️ Licencia y Legal

- **Licencia:** MIT License
- **Uso Legal:** Solo para gestionar ROMs que poseas legalmente
- **No incluye:** ROMs, juegos ni contenido protegido
- **Es una herramienta de gestión de archivos del usuario**

Ver [LICENSE](LICENSE) para detalles completos.

---

## 📝 Notas de la Versión

### Lo Nuevo en v1.0.2

- 🔐 **Corrección Crítica de API**: Solucionado el error "403 Forbidden" (Fortinet) al conectar con SteamGridDB.
- 🔄 **Rotación de User-Agent**: Ahora la app simula ser un navegador real para evitar bloqueos.
- ⏱️ **Rate Limiting Inteligente**: Mejor manejo de límites de peticiones para evitar baneos temporales.

### Lo Nuevo en v1.0.0

- ✅ Primera versión estable
- ✅ Arquitectura modular completa
- ✅ 7 plataformas soportadas
- ✅ Scanner MAME avanzado
- ✅ Sistema de metadatos con SteamGridDB
- ✅ Detección automática Nativo/Flatpak
- ✅ AppImage portable
- ✅ Documentación completa

### Bugs Corregidos

- ✓ ConfigWindow grab_set error en VirtualBox
- ✓ Scanner MAME timeout ajustado (5s → 30s)
- ✓ Platform field correcto para Wii/GameCube
- ✓ Actualización de nombres después de metadatos

---

## 🐛 Problemas Conocidos

- En algunos entornos virtuales (VirtualBox), los diálogos modales pueden tardar en aparecer
- MAME scanner requiere un MAME funcional instalado

---

## 📚 Documentación

- [README.md](README.md) - Guía completa
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - Solución de problemas
- [ARQUITECTURA_MODULAR.md](ARQUITECTURA_MODULAR.md) - Documentación técnica

---

## 🙏 Agradecimientos

- [Lutris](https://lutris.net/) - El mejor gestor de juegos para Linux
- [SteamGridDB](https://www.steamgriddb.com/) - Base de datos de artwork
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) - UI moderna

---

## 🔗 Enlaces

- **Repositorio:** [GitHub](https://github.com/TU_USUARIO/lutris_rom_manager)
- **Issues:** [Reportar Bug](https://github.com/TU_USUARIO/lutris_rom_manager/issues)
- **Discusiones:** [GitHub Discussions](https://github.com/TU_USUARIO/lutris_rom_manager/discussions)

---

**¡Gracias por usar L-ROM-Manager! 🎮✨**
