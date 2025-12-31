# Guía de Empaquetado - Lutris ROM Manager

## Método 1: Script Simple (Recomendado)

Este método crea un AppImage que instala las dependencias Python automáticamente en la primera ejecución.

```bash
chmod +x build_simple.sh
./build_simple.sh
```

**Ventajas:**
- Rápido y simple
- No requiere instalaciones previas complejas
- Funciona en cualquier distro con Python 3.6+
- Las dependencias se instalan con pip del usuario

**Resultado:** `Lutris-ROM-Manager-1.0.0.AppImage`

---

## Método 2: AppImage Builder (Completo)

Este método incluye todas las dependencias dentro del AppImage.

### Prerequisitos:

```bash
sudo apt update
sudo apt install -y python3-pip python3-setuptools patchelf desktop-file-utils \
                    libgdk-pixbuf2.0-dev fakeroot strace

pip3 install --user appimage-builder
export PATH="$HOME/.local/bin:$PATH"
```

### Construcción:

```bash
chmod +x build_appimage.sh
./build_appimage.sh
```

**Ventajas:**
- AppImage completamente autocontenido
- No requiere instalación de dependencias
- Mayor compatibilidad entre distros

**Resultado:** `Lutris-ROM-Manager-1.0.0-x86_64.AppImage`

---

## Distribución

### Hacer ejecutable:
```bash
chmod +x Lutris-ROM-Manager-*.AppImage
```

### Ejecutar:
```bash
./Lutris-ROM-Manager-*.AppImage
```

### Instalar en el sistema (opcional):
```bash
sudo mv Lutris-ROM-Manager-*.AppImage /usr/local/bin/lutris-rom-manager
```

---

## Compatibilidad

El AppImage debería funcionar en:
- Ubuntu 20.04+ y derivados
- Debian 10+
- Fedora 30+
- openSUSE Leap 15+
- Arch Linux
- Manjaro
- Linux Mint 20+
- PopOS 20.04+

**Requisitos mínimos:**
- Python 3.6+
- glibc 2.27+
- X11 o Wayland
- Tkinter (python3-tk)

---

## Solución de Problemas

### Error: "No se puede ejecutar"
```bash
chmod +x *.AppImage
```

### Error: "Missing dependencies"
El Método 1 instalará automáticamente. Para Método 2, regenera el AppImage.

### Error: Tkinter no encontrado
```bash
sudo apt install python3-tk
```

### Probar en otras distros
Puedes usar contenedores Docker para probar:

```bash
# Fedora
docker run -it --rm -e DISPLAY=$DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix \
    -v $(pwd):/app fedora:38 /app/Lutris-ROM-Manager-*.AppImage

# Arch
docker run -it --rm -e DISPLAY=$DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix \
    -v $(pwd):/app archlinux:latest /app/Lutris-ROM-Manager-*.AppImage
```

---

## Notas

- El AppImage NO modifica el sistema
- Las configuraciones se guardan en `~/.config/lutris_rom_manager/`
- El AppImage puede ejecutarse desde cualquier ubicación
- Para actualizar, simplemente reemplaza el archivo .AppImage

---

## Desarrollo

Para crear una nueva versión:

1. Actualiza VERSION en los scripts de construcción
2. Ejecuta el script de build
3. Prueba en diferentes distros
4. Distribuye el .AppImage resultante
