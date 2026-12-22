"""
Inyector Base - Funcionalidad común para todas las plataformas
"""
import os
import sqlite3
import time
from typing import Optional, Callable, Tuple

class BaseInjector:
    """Clase base para inyectores de ROMs"""
    
    def __init__(self, lutris_paths: dict, platform_config: dict, rom_folder: str, 
                 progress_callback: Optional[Callable] = None):
        self.lutris_paths = lutris_paths
        self.platform_config = platform_config
        self.rom_folder = rom_folder
        self.progress_callback = progress_callback
        
        self.db_path = lutris_paths['db_path']
        self.config_dir = lutris_paths['config_dir_main']
        self.runner = platform_config['runner']
        self.extensions = platform_config['extensions']
        self.platform_name = platform_config['platform_name']
    
    def _log(self, message: str, progress: Optional[int] = None):
        """Envía mensaje al callback de progreso"""
        if self.progress_callback:
            self.progress_callback(message, progress)
    
    def _clean_old_games(self):
        """Limpia juegos antiguos del runner"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        self._log(f"Limpiando juegos antiguos de {self.runner}...")
        
        # Obtener archivos de configuración antiguos
        cursor.execute("SELECT configpath FROM games WHERE runner = ?", (self.runner,))
        old_configs = cursor.fetchall()
        
        # Borrar archivos YAML
        for row in old_configs:
            config_id = row[0]
            if config_id:
                yaml_path = os.path.join(self.config_dir, f"{config_id}.yml")
                if os.path.exists(yaml_path):
                    try:
                        os.remove(yaml_path)
                    except Exception as e:
                        self._log(f"Error borrando {yaml_path}: {e}")
        
        # Limpiar base de datos
        cursor.execute("DELETE FROM games WHERE runner = ?", (self.runner,))
        conn.commit()
        conn.close()
    
    def _create_lutris_yaml(self, game_slug: str, rom_path: str, timestamp: int, 
                           yaml_content: str) -> str:
        """Crea archivo YAML de configuración"""
        base_name = f"{game_slug}-{timestamp}"
        filename = f"{base_name}.yml"
        full_path = os.path.join(self.config_dir, filename)
        
        if not os.path.exists(self.config_dir):
            os.makedirs(self.config_dir, exist_ok=True)
        
        with open(full_path, "w", encoding='utf-8') as f:
            f.write(yaml_content.strip())
        
        return base_name
    
    def _insert_game_to_db(self, cursor, game_name: str, game_slug: str, 
                          config_id: str, timestamp: int):
        """Inserta juego en la base de datos"""
        cursor.execute("""
            INSERT INTO games (
                name, slug, runner, executable, directory, configpath, 
                installed, installed_at, platform, lastplayed,
                has_custom_banner, has_custom_icon, has_custom_coverart_big, playtime
            )
            VALUES (?, ?, ?, NULL, NULL, ?, 1, ?, ?, 0, 0, 0, 0, 0)
        """, (game_name, game_slug, self.runner, config_id, timestamp, self.platform_name))
    
    def inject_roms(self, clean_old: bool = True, custom_extensions: Optional[list] = None,
                   **kwargs) -> Tuple[int, Optional[str]]:
        """
        Método base para inyectar ROMs
        Las subclases pueden sobrescribir para personalizar
        """
        if not os.path.exists(self.rom_folder):
            return (0, f"No existe la carpeta: {self.rom_folder}")
        
        if clean_old:
            self._clean_old_games()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        current_time = int(time.time())
        count = 0
        errors = []
        
        # Determinar extensiones a usar
        extensions = custom_extensions if custom_extensions else self.extensions
        
        # Listar archivos
        try:
            recursive = kwargs.get('recursive', False)
            if recursive:
                rom_files = []
                for root, _dirs, files in os.walk(self.rom_folder, followlinks=False):
                    for f in files:
                        if any(f.lower().endswith(ext) for ext in extensions):
                            rel = os.path.relpath(os.path.join(root, f), self.rom_folder)
                            rom_files.append(rel)
            else:
                rom_files = [f for f in os.listdir(self.rom_folder) 
                                        if any(f.lower().endswith(ext) for ext in extensions)]

            files = os.listdir(self.rom_folder)
        except Exception as e:
            return (0, f"Error leyendo carpeta: {e}")
        
        # Filtrar por extensión
        total_files = len(rom_files)
        
        if total_files == 0:
            return (0, f"No se encontraron archivos con extensiones {', '.join(extensions)}")
        
        self._log(f"Inyectando {total_files} juegos desde: {self.rom_folder}")
        
        # Obtener game_map del scanner si está disponible
        game_map = kwargs.get('game_map', {})
        
        for idx, rel_path in enumerate(rom_files):
            try:
                filename = os.path.basename(rel_path)

                game_slug = os.path.splitext(filename)[0]
                
                # Usar nombre del game_map si está disponible (MAME scanner)
                game_name = game_map.get(game_slug, game_slug)
                
                full_rom_path = os.path.join(self.rom_folder, rel_path)
                
                unique_time = current_time + count
                
                # Crear YAML (método abstracto que cada plataforma implementa)
                config_id = self._create_yaml_for_game(game_slug, full_rom_path, unique_time, **kwargs)
                
                # Insertar en DB
                self._insert_game_to_db(cursor, game_name, game_slug, config_id, unique_time)
                
                count += 1
                progress = int((idx + 1) / total_files * 100)
                self._log(f"Agregado: {game_name}", progress)
                
            except Exception as e:
                error_msg = f"Error con {rel_path}: {e}"
                errors.append(error_msg)
                self._log(error_msg)
        
        conn.commit()
        conn.close()
        
        self._log(f"Inyeccion completa! {count}/{total_files} juegos agregados.", 100)
        
        if errors:
            error_summary = "\n".join(errors[:5])
            if len(errors) > 5:
                error_summary += f"\n... y {len(errors) - 5} errores mas"
            return (count, error_summary)
        
        return (count, None)
    
    def _create_yaml_for_game(self, game_slug: str, rom_path: str, timestamp: int, **kwargs) -> str:
        """
        Método que debe ser implementado por cada plataforma
        Retorna el config_id
        """
        raise NotImplementedError("Cada plataforma debe implementar _create_yaml_for_game")
