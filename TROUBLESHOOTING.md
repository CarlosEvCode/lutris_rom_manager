# Lutris ROM Manager - Solución de Problemas

## Error: "No module named pip"

### Problema
```
/usr/bin/python3: No module named pip
ModuleNotFoundError: No module named 'customtkinter'
```

### Causa
El AppImage necesita instalar dependencias Python la primera vez que se ejecuta, pero tu sistema no tiene `pip` instalado.

### Solución

#### Opción 1: Instalar pip (Recomendado)

**Arch Linux / CachyOS / Manjaro:**
```bash
sudo pacman -S python-pip
```

**Ubuntu / Debian / Linux Mint:**
```bash
sudo apt install python3-pip
```

**Fedora:**
```bash
sudo dnf install python3-pip
```

**openSUSE:**
```bash
sudo zypper install python3-pip
```

Después de instalar pip, ejecuta el AppImage nuevamente.

#### Opción 2: Instalar dependencias manualmente

Si no quieres instalar pip desde los repositorios, instala solo las dependencias necesarias:

**Arch Linux / CachyOS / Manjaro:**
```bash
pip install --user customtkinter Pillow
```

O desde los repositorios:
```bash
sudo pacman -S python-pillow
yay -S python-customtkinter  # O desde AUR
```

**Ubuntu / Debian / Linux Mint:**
```bash
pip3 install --user customtkinter Pillow
```

**Fedora:**
```bash
pip3 install --user customtkinter Pillow
```

---

## Error: "No module named tkinter"

### Problema
```
ModuleNotFoundError: No module named 'tkinter'
```

### Solución

**Arch Linux / CachyOS / Manjaro:**
```bash
sudo pacman -S tk
```

**Ubuntu / Debian / Linux Mint:**
```bash
sudo apt install python3-tk
```

**Fedora:**
```bash
sudo dnf install python3-tkinter
```

---

## AppImage no ejecuta / Permission denied

### Solución
```bash
chmod +x Lutris-ROM-Manager-1.0.0.AppImage
./Lutris-ROM-Manager-1.0.0.AppImage
```

---

## No detecta instalación de Lutris

### Verificar instalación

**Flatpak:**
```bash
flatpak list | grep lutris
# Debería mostrar: net.lutris.Lutris
```

**Nativo:**
```bash
which lutris
ls ~/.config/lutris/
```

### Solución
- Asegúrate de tener Lutris instalado
- En la ventana de configuración, selecciona manualmente el tipo de instalación
- Si usas Flatpak, la ruta es: `~/.var/app/net.lutris.Lutris/`
- Si es nativo, la ruta es: `~/.config/lutris/`

---

## Metadatos no se descargan

### Verificar API Key
1. Abre Configuración en la app
2. Verifica que tu API Key esté correcta
3. Prueba en: https://www.steamgriddb.com/

### Verificar conexión
```bash
curl -H "Authorization: Bearer TU_API_KEY" \
  https://www.steamgriddb.com/api/v2/search/autocomplete/mario
```

### Para re-descargar metadatos
Si los metadatos están corruptos o quieres actualizarlos:

```bash
# Eliminar imágenes existentes
rm -rf ~/.local/share/lutris/coverart/*
rm -rf ~/.local/share/lutris/banners/*
rm -rf ~/.local/share/icons/hicolor/*/apps/lutris_*

# O para Flatpak:
rm -rf ~/.var/app/net.lutris.Lutris/data/lutris/coverart/*
rm -rf ~/.var/app/net.lutris.Lutris/data/lutris/banners/*
```

Luego ejecuta "Descargar Metadatos" nuevamente.

---

## Scanner MAME no funciona

### Verificar MAME
```bash
# Probar MAME directamente
/ruta/a/mame -listfull mslug
```

### Timeout muy corto
El scanner usa timeout de 30 segundos. Si tu MAME es muy lento:
1. Verifica que tu MAME AppImage tenga permisos de ejecución
2. Prueba con ROMs más pequeños primero

---

## Errores de permisos en base de datos

### Flatpak
```bash
# Verificar permisos
ls -la ~/.var/app/net.lutris.Lutris/data/lutris/pga.db

# Debe ser escribible por tu usuario
chmod 644 ~/.var/app/net.lutris.Lutris/data/lutris/pga.db
```

### Nativo
```bash
ls -la ~/.local/share/lutris/pga.db
chmod 644 ~/.local/share/lutris/pga.db
```

---

## Problemas de compatibilidad entre distros

### Arch-based (CachyOS, Manjaro, EndeavourOS)
- Requiere `python-pip` explícitamente
- Algunas dependencias pueden estar en AUR

### Debian-based (Ubuntu, Mint, Pop!_OS)
- Generalmente funciona out-of-the-box
- Asegúrate de tener `python3-tk` instalado

### Fedora / RHEL
- Usa `dnf` en lugar de `apt`
- Tkinter se llama `python3-tkinter`

### NixOS
El AppImage debería funcionar, pero si tienes problemas:
```bash
nix-shell -p python3 python3Packages.pip python3Packages.tkinter
```

---

## Registro de errores

Para obtener más información sobre errores:

```bash
# Ejecutar con output de debug
./Lutris-ROM-Manager-1.0.0.AppImage 2>&1 | tee appimage.log
```

---

## Contacto / Reportar bugs

Si ninguna solución funciona:
1. Ejecuta con debug: `./Lutris-ROM-Manager-1.0.0.AppImage 2>&1 > error.log`
2. Incluye información del sistema:
   ```bash
   uname -a
   python3 --version
   which pip
   ```
3. Reporta el bug con los logs

---

## Alternativa: Ejecutar desde código fuente

Si el AppImage no funciona en tu sistema:

```bash
git clone <repository>
cd lutris_rom_manager

# Instalar dependencias
pip install --user -r requirements.txt

# Ejecutar
python3 main.py
```

---

**Última actualización:** Diciembre 2025  
**Versión AppImage:** 1.0.0
