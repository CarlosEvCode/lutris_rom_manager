"""
Inyector de ROMs de MAME
"""
import os
from core.base_injector import BaseInjector

class MAMEInjector(BaseInjector):
    """Inyector específico para MAME con working_dir"""
    
    def _create_yaml_for_game(self, game_slug: str, rom_path: str, timestamp: int, **kwargs) -> str:
        """Crea YAML específico para MAME"""
        # MAME necesita working_dir apuntando a la carpeta de ROMs
        working_dir = os.path.dirname(rom_path)
        
        yaml_content = f"""game:
  main_file: "{rom_path}"
  working_dir: "{working_dir}"
system:
  disable_runtime: true
  prefer_system_libs: true
"""
        return self._create_lutris_yaml(game_slug, rom_path, timestamp, yaml_content)

