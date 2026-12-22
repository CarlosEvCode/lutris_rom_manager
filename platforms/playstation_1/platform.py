"""
Plataforma PlayStation 1
"""
from ..base_platform import BasePlatform
from .injector import PlayStation1Injector
from .metadata import PlayStation1Metadata

class PlayStation1Platform(BasePlatform):
    """Implementación de PlayStation 1"""
    
    def get_config(self) -> dict:
        """Configuración de PS1"""
        return {
            'runner': 'duckstation',
            'platform_name': 'Sony PlayStation',
            'extensions': ['.chd', '.cue', '.bin', '.pbp', '.ecm'],
            'has_special_features': False,
            'disable_runtime': False
        }
    
    def get_injector(self, lutris_paths: dict, rom_folder: str, progress_callback=None):
        """Retorna inyector de PS1"""
        return PlayStation1Injector(
            lutris_paths=lutris_paths,
            platform_config=self.get_config(),
            rom_folder=rom_folder,
            progress_callback=progress_callback
        )
    
    def get_metadata_downloader(self, lutris_paths: dict, api_key: str, progress_callback=None):
        """Retorna descargador de metadatos de PS1"""
        return PlayStation1Metadata(
            lutris_paths=lutris_paths,
            api_key=api_key,
            runner='duckstation',
            progress_callback=progress_callback
        )
    
    def validate_rom_file(self, filename: str) -> bool:
        """Valida extensión del archivo"""
        return any(filename.lower().endswith(ext) for ext in self.get_config()['extensions'])
    
    def get_display_info(self) -> dict:
        """Info para mostrar en GUI"""
        return {
            'name': 'PlayStation 1',
            'runner': 'DuckStation',
            'icon': '🎮',
            'extensions': '.chd, .cue, .bin, .pbp, .ecm'
        }
