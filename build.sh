#!/bin/bash
# Script de construcción para L-ROM-Manager AppImage
# Usa PyInstaller + appimagetool para crear AppImage portable

set -e

APP_NAME="L-ROM-Manager"
VERSION="1.0.2"

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Building ${APP_NAME} v${VERSION}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Verificar herramientas requeridas
if [ ! -d ".venv" ]; then
    echo "Error: Entorno virtual .venv no encontrado"
    exit 1
fi

if [ ! -f "appimagetool-x86_64.AppImage" ]; then
    echo "Error: appimagetool-x86_64.AppImage no encontrado"
    exit 1
fi

# Paso 1: Limpiar builds anteriores
echo "[1/5] Limpiando builds anteriores..."
rm -rf build dist AppDir ${APP_NAME}-${VERSION}.AppImage*

# Paso 2: Construir con PyInstaller
echo "[2/5] Construyendo con PyInstaller..."
.venv/bin/python -m PyInstaller lutris_rom_manager.spec --noconfirm

# Paso 3: Crear estructura AppDir
echo "[3/5] Creando estructura AppDir..."
mkdir -p AppDir/usr/bin
# Copiar desde la salida de PyInstaller (puede ser lutris-rom-manager o l-rom-manager)
if [ -d "dist/l-rom-manager" ]; then
    cp -r dist/l-rom-manager/* AppDir/usr/bin/
else
    cp -r dist/lutris-rom-manager/* AppDir/usr/bin/
fi

# Crear AppRun
cat > AppDir/AppRun << 'EOF'
#!/bin/bash
SELF=$(readlink -f "$0")
HERE=${SELF%/*}
export PATH="${HERE}/usr/bin:${PATH}"
export LD_LIBRARY_PATH="${HERE}/usr/lib:${LD_LIBRARY_PATH}"
cd "${HERE}/usr/bin"
exec "./l-rom-manager" "$@"
EOF
chmod +x AppDir/AppRun

# Crear .desktop
cat > AppDir/l-rom-manager.desktop << 'EOF'
[Desktop Entry]
Type=Application
Name=L-ROM-Manager
Comment=Gestor de ROMs
Exec=l-rom-manager
Icon=l-rom-manager
Categories=Game;Utility;
EOF

# Copiar ícono
cp icon.png AppDir/l-rom-manager.png

# Paso 4: Crear AppImage
echo "[4/5] Empaquetando AppImage..."
ARCH=x86_64 ./appimagetool-x86_64.AppImage AppDir ${APP_NAME}-${VERSION}.AppImage

# Paso 5: Generar checksum
echo "[5/5] Generando checksum SHA256..."
sha256sum ${APP_NAME}-${VERSION}.AppImage > ${APP_NAME}-${VERSION}.AppImage.sha256

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  ✓ Build completado exitosamente"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
ls -lh ${APP_NAME}-${VERSION}.AppImage*
cat ${APP_NAME}-${VERSION}.AppImage.sha256
echo ""
