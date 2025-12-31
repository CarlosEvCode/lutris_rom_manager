#!/bin/bash
# Script para construir AppImage de Lutris ROM Manager

set -e

echo "=== Construyendo Lutris ROM Manager AppImage ==="

# Variables
APP_NAME="Lutris-ROM-Manager"
VERSION="1.0.0"
ARCH="x86_64"

# Colores
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Verificar dependencias
echo -e "${YELLOW}Verificando dependencias...${NC}"

if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: python3 no está instalado${NC}"
    exit 1
fi

# Verificar appimage-builder
if ! command -v appimage-builder &> /dev/null; then
    echo -e "${YELLOW}appimage-builder no encontrado. Instalando...${NC}"
    sudo apt update
    sudo apt install -y python3-pip python3-setuptools patchelf desktop-file-utils libgdk-pixbuf2.0-dev fakeroot strace
    pip3 install --user appimage-builder
    
    # Agregar al PATH si es necesario
    export PATH="$HOME/.local/bin:$PATH"
    
    if ! command -v appimage-builder &> /dev/null; then
        echo -e "${RED}Error: No se pudo instalar appimage-builder${NC}"
        echo "Intenta instalarlo manualmente: pip3 install --user appimage-builder"
        exit 1
    fi
fi

echo -e "${GREEN}✓ Dependencias verificadas${NC}"

# Limpiar construcciones anteriores
echo -e "${YELLOW}Limpiando construcciones anteriores...${NC}"
rm -rf AppDir
rm -f *.AppImage
rm -f appimage-builder-cache

# Crear estructura AppDir
echo -e "${YELLOW}Creando estructura AppDir...${NC}"
mkdir -p AppDir/usr/bin
mkdir -p AppDir/usr/share/applications
mkdir -p AppDir/usr/share/icons/hicolor/256x256/apps
mkdir -p AppDir/usr/lib/python3.8/site-packages

# Copiar aplicación
echo -e "${YELLOW}Copiando archivos de la aplicación...${NC}"
cp -r core AppDir/usr/bin/
cp -r gui AppDir/usr/bin/
cp -r platforms AppDir/usr/bin/
cp main.py AppDir/usr/bin/lutris-rom-manager.py

# Instalar dependencias Python
echo -e "${YELLOW}Instalando dependencias Python...${NC}"
pip3 install --target=AppDir/usr/lib/python3.8/site-packages -r requirements.txt

# Crear icono (placeholder si no existe)
if [ ! -f "icon.png" ]; then
    echo -e "${YELLOW}Creando icono placeholder...${NC}"
    convert -size 256x256 xc:blue -pointsize 72 -fill white -gravity center -annotate +0+0 "LRM" icon.png 2>/dev/null || {
        # Si ImageMagick no está disponible, crear icono simple
        python3 -c "
from PIL import Image, ImageDraw, ImageFont
img = Image.new('RGB', (256, 256), color='#2196F3')
draw = ImageDraw.Draw(img)
draw.rectangle([20, 20, 236, 236], outline='white', width=5)
draw.text((128, 128), 'LRM', fill='white', anchor='mm', font=ImageFont.load_default())
img.save('icon.png')
"
    fi
fi

cp icon.png AppDir/usr/share/icons/hicolor/256x256/apps/lutris-rom-manager.png

# Crear archivo .desktop actualizado
echo -e "${YELLOW}Creando archivo .desktop...${NC}"
cat > AppDir/usr/share/applications/lutris-rom-manager.desktop << 'EOF'
[Desktop Entry]
Version=1.0
Type=Application
Name=Lutris ROM Manager
Comment=Gestiona tus ROMs en Lutris con metadatos automáticos
Exec=lutris-rom-manager.py
Icon=lutris-rom-manager
Terminal=false
Categories=Game;Utility;
Keywords=lutris;roms;games;emulation;
EOF

# Crear AppRun
echo -e "${YELLOW}Creando AppRun...${NC}"
cat > AppDir/AppRun << 'APPRUN_EOF'
#!/bin/bash
# AppRun para Lutris ROM Manager

APPDIR="$(dirname "$(readlink -f "$0")")"

# Configurar Python
export PYTHONHOME="$APPDIR/usr"
export PYTHONPATH="$APPDIR/usr/lib/python3.8/site-packages:$APPDIR/usr/lib/python3/dist-packages"
export PATH="$APPDIR/usr/bin:$PATH"

# Configurar Tk/Tcl
export TCL_LIBRARY="$APPDIR/usr/share/tcltk/tcl8.6"
export TK_LIBRARY="$APPDIR/usr/share/tcltk/tk8.6"
export TKPATH="$APPDIR/usr/lib/x86_64-linux-gnu"

# Configurar librerías
export LD_LIBRARY_PATH="$APPDIR/usr/lib:$APPDIR/usr/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH"

# Ejecutar aplicación
cd "$APPDIR/usr/bin"
exec python3 lutris-rom-manager.py "$@"
APPRUN_EOF

chmod +x AppDir/AppRun

# Construir AppImage
echo -e "${YELLOW}Construyendo AppImage...${NC}"
appimage-builder --recipe AppImageBuilder.yml --skip-test

# Renombrar AppImage
if [ -f "Lutris ROM Manager-1.0.0-x86_64.AppImage" ]; then
    mv "Lutris ROM Manager-1.0.0-x86_64.AppImage" "${APP_NAME}-${VERSION}-${ARCH}.AppImage"
elif [ -f "*.AppImage" ]; then
    mv *.AppImage "${APP_NAME}-${VERSION}-${ARCH}.AppImage"
fi

# Verificar resultado
if [ -f "${APP_NAME}-${VERSION}-${ARCH}.AppImage" ]; then
    chmod +x "${APP_NAME}-${VERSION}-${ARCH}.AppImage"
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}✓ AppImage creado exitosamente!${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo -e "Archivo: ${YELLOW}${APP_NAME}-${VERSION}-${ARCH}.AppImage${NC}"
    echo -e "Tamaño: $(du -h "${APP_NAME}-${VERSION}-${ARCH}.AppImage" | cut -f1)"
    echo ""
    echo "Para ejecutar:"
    echo "  ./${APP_NAME}-${VERSION}-${ARCH}.AppImage"
    echo ""
    echo "Para instalar en el sistema:"
    echo "  chmod +x ${APP_NAME}-${VERSION}-${ARCH}.AppImage"
    echo "  sudo mv ${APP_NAME}-${VERSION}-${ARCH}.AppImage /usr/local/bin/"
else
    echo -e "${RED}Error: No se pudo crear el AppImage${NC}"
    exit 1
fi
