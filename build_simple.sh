#!/bin/bash
# Script simplificado para crear AppImage con appimagetool
# Usa el método más simple y confiable

set -e

echo "=== Construcción Simple de AppImage ==="

APP_NAME="Lutris-ROM-Manager"
VERSION="1.0.0"

# Limpiar
rm -rf AppDir *.AppImage

# Crear estructura
mkdir -p AppDir/usr/bin
mkdir -p AppDir/usr/share/applications
mkdir -p AppDir/usr/share/icons/hicolor/256x256/apps

# Copiar aplicación completa
echo "Copiando aplicación..."
cp -r core gui platforms AppDir/usr/bin/
cp main.py AppDir/usr/bin/lutris-rom-manager.py

# Instalar solo CustomTkinter (puro Python, portable)
echo "Instalando CustomTkinter en AppImage..."
mkdir -p AppDir/usr/lib/python-packages
python3 -m pip install --target=AppDir/usr/lib/python-packages customtkinter 2>&1 | grep -v "WARNING"

if [ $? -eq 0 ]; then
    echo "✓ CustomTkinter instalado en AppImage"
else
    echo "❌ Error instalando CustomTkinter. Verifica que pip esté instalado."
    exit 1
fi

# Crear wrapper inteligente
cat > AppDir/usr/bin/lutris-rom-manager-wrapper.sh << 'EOF'
#!/bin/bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_LIB="$SCRIPT_DIR/../lib/python-packages"

# Agregar CustomTkinter empaquetado al PYTHONPATH
export PYTHONPATH="$APP_LIB:$PYTHONPATH"

# Verificar dependencias del sistema
MISSING=""

if ! python3 -c "import tkinter" 2>/dev/null; then
    MISSING="${MISSING}  • tkinter (python3-tk)\n"
fi

if ! python3 -c "from PIL import Image" 2>/dev/null; then
    MISSING="${MISSING}  • Pillow (python3-pil o python-pillow)\n"
fi

if [ -n "$MISSING" ]; then
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "  ❌ Faltan dependencias del sistema"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "Instala las siguientes dependencias:"
    echo ""
    echo -e "$MISSING"
    echo ""
    echo "Arch/CachyOS/Manjaro:"
    echo "  sudo pacman -S tk python-pillow"
    echo ""
    echo "Ubuntu/Debian/Mint:"
    echo "  sudo apt install python3-tk python3-pil"
    echo ""
    echo "Fedora:"
    echo "  sudo dnf install python3-tkinter python3-pillow"
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    exit 1
fi

cd "$SCRIPT_DIR"
exec python3 lutris-rom-manager.py "$@"
EOF

chmod +x AppDir/usr/bin/lutris-rom-manager-wrapper.sh

# Copiar icono existente
echo "Copiando icono..."
if [ -f "icon.png" ]; then
    cp icon.png AppDir/usr/share/icons/hicolor/256x256/apps/lutris-rom-manager.png
    echo "✓ Icono copiado"
else
    echo "⚠ icon.png no encontrado, creando icono placeholder..."
    python3 << 'PYEOF'
from PIL import Image, ImageDraw
img = Image.new('RGB', (256, 256), color='#1976D2')
draw = ImageDraw.Draw(img)
draw.rectangle([20, 20, 236, 236], outline='white', width=6)
draw.ellipse([80, 80, 176, 176], fill='white')
draw.rectangle([100, 140, 156, 200], fill='#1976D2')
img.save('AppDir/usr/share/icons/hicolor/256x256/apps/lutris-rom-manager.png')
print("Icono placeholder creado")
PYEOF
fi

# Crear .desktop
cat > AppDir/usr/share/applications/lutris-rom-manager.desktop << 'EOF'
[Desktop Entry]
Version=1.0
Type=Application
Name=Lutris ROM Manager
Comment=Gestiona tus ROMs en Lutris
Exec=lutris-rom-manager-wrapper.sh
Icon=lutris-rom-manager
Terminal=false
Categories=Game;Utility;
EOF

# Copiar .desktop a raíz
cp AppDir/usr/share/applications/lutris-rom-manager.desktop AppDir/

# Crear link simbólico del icono
ln -sf usr/share/icons/hicolor/256x256/apps/lutris-rom-manager.png AppDir/lutris-rom-manager.png

# Crear AppRun simple
cat > AppDir/AppRun << 'EOF'
#!/bin/bash
APPDIR="$(dirname "$(readlink -f "$0")")"
cd "$APPDIR/usr/bin"
exec bash "$APPDIR/usr/bin/lutris-rom-manager-wrapper.sh" "$@"
EOF

chmod +x AppDir/AppRun

# Descargar appimagetool si no existe
if [ ! -f "appimagetool-x86_64.AppImage" ]; then
    echo "Descargando appimagetool..."
    wget -q https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-x86_64.AppImage
    chmod +x appimagetool-x86_64.AppImage
fi

# Crear AppImage
echo "Creando AppImage..."
ARCH=x86_64 ./appimagetool-x86_64.AppImage AppDir "${APP_NAME}-${VERSION}.AppImage"

if [ -f "${APP_NAME}-${VERSION}.AppImage" ]; then
    chmod +x "${APP_NAME}-${VERSION}.AppImage"
    echo ""
    echo "========================================="
    echo "✓ AppImage creado: ${APP_NAME}-${VERSION}.AppImage"
    echo "Tamaño: $(du -h "${APP_NAME}-${VERSION}.AppImage" | cut -f1)"
    echo "========================================="
    echo ""
    echo "Ejecutar: ./${APP_NAME}-${VERSION}.AppImage"
else
    echo "Error: No se creó el AppImage"
    exit 1
fi
