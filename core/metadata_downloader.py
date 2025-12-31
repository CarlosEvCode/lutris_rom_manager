"""
Descargador de Metadatos desde SteamGridDB
"""
import os
import sqlite3
import urllib.request
import urllib.parse
import json
import time
import ssl
import shutil
from io import BytesIO
from PIL import Image

class MetadataDownloader:
    """Clase para descargar metadatos (covers, banners, iconos) desde SteamGridDB"""
    
    def __init__(self, lutris_paths, api_key, runner, progress_callback=None):
        """
        Args:
            lutris_paths: Dict con rutas de Lutris
            api_key: API Key de SteamGridDB
            runner: Runner de Lutris (ej: 'duckstation', 'mame')
            progress_callback: Función callback(message, progress)
        """
        self.lutris_paths = lutris_paths
        self.api_key = api_key
        self.runner = runner
        self.progress_callback = progress_callback
        
        self.db_path = lutris_paths['db_path']
        self.covers_dir = lutris_paths['covers_dir']
        self.banners_dir = lutris_paths['banners_dir']
        self.lutris_icons_dir = lutris_paths['lutris_icons_dir']
        self.system_icons_dir = lutris_paths['system_icons_dir']
        
        # SSL Bypass
        self.ctx = ssl.create_default_context()
        self.ctx.check_hostname = False
        self.ctx.verify_mode = ssl.CERT_NONE
        
        # Correcciones manuales de nombres
        self.manual_fixes = {
            "BloodyRoarII": "Bloody Roar 2",
            "kof2002": "The King of Fighters 2002",
            "MarvelVsCapcom": "Marvel vs. Capcom: Clash of Super Heroes"
        }
    
    def _log(self, message, progress=None):
        """Envía un mensaje al callback de progreso"""
        if self.progress_callback:
            self.progress_callback(message, progress)
        else:
            print(message)
    
    def _ensure_directories(self):
        """Crea los directorios necesarios si no existen"""
        dirs = [self.covers_dir, self.banners_dir, self.lutris_icons_dir, self.system_icons_dir]
        for d in dirs:
            if not os.path.exists(d):
                try:
                    os.makedirs(d, exist_ok=True)
                except Exception as e:
                    self._log(f"⚠️ Error creando directorio {d}: {e}")
    
    def _clean_name(self, name):
        """Limpia el nombre del juego para mejorar las búsquedas"""
        import re
        clean = name
        # Separar camelCase
        clean = re.sub(r'([a-z])([A-Z])', r'\1 \2', clean)
        # Separar números
        clean = re.sub(r'(\D)(\d)', r'\1 \2', clean)
        # Quitar extensión
        clean = os.path.splitext(clean)[0]
        # Reemplazar _ y .
        clean = clean.replace("_", " ").replace(".", " ")
        # Quitar paréntesis y corchetes
        clean = re.sub(r'\(.*?\)', '', clean)
        clean = re.sub(r'\[.*?\]', '', clean)
        # Normalizar espacios
        clean = re.sub(r'\s+', ' ', clean).strip()
        return clean
    
    def _search_steamgriddb(self, query):
        """Busca un juego en SteamGridDB"""
        url = f"https://www.steamgriddb.com/api/v2/search/autocomplete/{urllib.parse.quote(query)}"
        headers = {'Authorization': f'Bearer {self.api_key}'}
        
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, context=self.ctx, timeout=10) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            self._log(f"⚠️ Error buscando '{query}': {e}")
            return None
    
    def _get_images(self, game_id):
        """Obtiene las URLs de las imágenes de un juego"""
        base = "https://www.steamgriddb.com/api/v2"
        headers = {'Authorization': f'Bearer {self.api_key}'}
        urls = {}
        
        try:
            # Cover (Grid 600x900)
            req = urllib.request.Request(
                f"{base}/grids/game/{game_id}?dimensions=600x900&styles=alternate,material",
                headers=headers
            )
            with urllib.request.urlopen(req, context=self.ctx, timeout=10) as resp:
                data = json.loads(resp.read().decode())
                if data.get('data'):
                    urls['cover'] = data['data'][0]['url']
            
            # Banner (Hero)
            req = urllib.request.Request(f"{base}/heroes/game/{game_id}", headers=headers)
            with urllib.request.urlopen(req, context=self.ctx, timeout=10) as resp:
                data = json.loads(resp.read().decode())
                if data.get('data'):
                    urls['banner'] = data['data'][0]['url']
            
            # Icon
            req = urllib.request.Request(f"{base}/icons/game/{game_id}", headers=headers)
            with urllib.request.urlopen(req, context=self.ctx, timeout=10) as resp:
                data = json.loads(resp.read().decode())
                if data.get('data'):
                    urls['icon'] = data['data'][0]['url']
        
        except Exception as e:
            self._log(f"⚠️ Error obteniendo imágenes para game_id {game_id}: {e}")
        
        return urls
    
    def _download_file(self, url, path):
        """Descarga un archivo desde una URL"""
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, context=self.ctx, timeout=30) as r:
                with open(path, 'wb') as f:
                    f.write(r.read())
            return True
        except Exception as e:
            self._log(f"⚠️ Error descargando {url}: {e}")
            return False
    
    def _download_and_convert_icon(self, url, save_path):
        """Descarga una imagen y la convierte a PNG real usando Pillow"""
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, context=self.ctx, timeout=30) as response:
                img_data = response.read()
                image = Image.open(BytesIO(img_data))
                image.save(save_path, "PNG")
            return True
        except Exception as e:
            self._log(f"⚠️ Error convirtiendo icono: {e}")
            return False
    
    def download_metadata(self, skip_existing=True):
        """
        Descarga metadatos para todos los juegos del runner
        
        Args:
            skip_existing: Si es True, salta juegos que ya tienen todos los metadatos
        
        Returns:
            tuple: (num_updated, error_message)
        """
        if not self.api_key:
            return (0, "❌ No hay API Key configurada")
        
        self._ensure_directories()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        self._log(f"🎨 Descargando metadatos para: {self.runner}")
        
        cursor.execute(
            "SELECT id, slug, name FROM games WHERE runner = ? AND installed = 1",
            (self.runner,)
        )
        games = cursor.fetchall()
        
        if not games:
            conn.close()
            return (0, f"⚠️ No se encontraron juegos instalados para {self.runner}")
        
        total_games = len(games)
        count = 0
        
        for idx, (game_id, slug, raw_name) in enumerate(games):
            # Rutas de los archivos
            p_cover = os.path.join(self.covers_dir, f"{slug}.jpg")
            p_banner = os.path.join(self.banners_dir, f"{slug}.jpg")
            p_icon_lutris = os.path.join(self.lutris_icons_dir, f"{slug}.png")
            p_icon_system = os.path.join(self.system_icons_dir, f"lutris_{slug}.png")
            
            # Saltar si ya existen todos los archivos
            if skip_existing and all(os.path.exists(p) for p in [p_cover, p_banner, p_icon_system]):
                progress = int((idx + 1) / total_games * 100)
                self._log(f"⏩ Saltando {slug} (Ya existe)", progress)
                continue
            
            progress = int((idx + 1) / total_games * 100)
            self._log(f"🔍 Procesando: {slug}", progress)
            
            # Preparar candidatos de búsqueda
            clean_name = self._clean_name(raw_name)
            candidates = []
            
            # Primero intentar con corrección manual
            if slug in self.manual_fixes:
                candidates.append(self.manual_fixes[slug])
            
            # Luego con el nombre limpio
            if clean_name not in candidates:
                candidates.append(clean_name)
            
            # Finalmente con el nombre original
            if raw_name not in candidates:
                candidates.append(raw_name)
            
            found_id = None
            found_name = None
            
            # Intentar buscar con cada candidato
            for candidate in candidates:
                result = self._search_steamgriddb(candidate)
                if result and result.get('success') and result.get('data'):
                    found_id = result['data'][0]['id']
                    found_name = result['data'][0]['name']
                    self._log(f"   ✅ Encontrado: {found_name}")
                    break
                time.sleep(0.2)  # Rate limiting
            
            if found_id:
                images = self._get_images(found_id)
                updated = False
                
                # Descargar cover si no existe
                if images.get('cover') and not os.path.exists(p_cover):
                    if self._download_file(images['cover'], p_cover):
                        updated = True
                
                # Descargar banner si no existe
                if images.get('banner') and not os.path.exists(p_banner):
                    if self._download_file(images['banner'], p_banner):
                        updated = True
                
                # Descargar y convertir icono si no existe
                if images.get('icon') and not os.path.exists(p_icon_system):
                    if self._download_and_convert_icon(images['icon'], p_icon_lutris):
                        try:
                            shutil.copy2(p_icon_lutris, p_icon_system)
                            self._log("   🎨 Icono instalado")
                            updated = True
                        except Exception as e:
                            self._log(f"   ⚠️ Error copiando icono: {e}")
                
                # Actualizar base de datos
                if updated:
                    try:
                        cursor.execute("""
                            UPDATE games
                            SET name=?, sortname=?, 
                                has_custom_banner=1, has_custom_icon=1, has_custom_coverart_big=1
                            WHERE id=?
                        """, (found_name, found_name, game_id))
                        count += 1
                        conn.commit()
                    except sqlite3.Error as e:
                        self._log(f"   ⚠️ Error actualizando DB: {e}")
            else:
                self._log(f"   ❌ No se encontró en SteamGridDB")
        
        conn.close()
        
        self._log(f"🎉 ¡Completado! {count} juegos actualizados.", 100)
        
        # Sugerencia para actualizar cache
        if count > 0:
            self._log("\n💡 Recomendación: Ejecuta estos comandos para actualizar el cache:")
            self._log(f"   gtk-update-icon-cache -f -t {os.path.dirname(self.system_icons_dir)}")
            self._log("   rm -rf ~/.cache/lutris/coverart/*")
        
        return (count, None)
