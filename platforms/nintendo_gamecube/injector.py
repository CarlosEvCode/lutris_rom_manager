"""
Inyector de ROMs de Nintendo GameCube
"""
from core.base_injector import BaseInjector

class NintendoGameCubeInjector(BaseInjector):
    """Inyector específico para Nintendo GameCube con Dolphin"""
    
    def _create_yaml_for_game(self, game_slug: str, rom_path: str, timestamp: int, **kwargs) -> str:
        """Crea YAML específico para Dolphin (GameCube)"""
        yaml_content = f"""game:
  main_file: '{rom_path}'
  platform: '0'
system: {{}}
"""
        return self._create_lutris_yaml(game_slug, rom_path, timestamp, yaml_content)
