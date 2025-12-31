"""
Inyector de ROMs de Nintendo 3DS
"""
from core.base_injector import BaseInjector

class Nintendo3DSInjector(BaseInjector):
    """Inyector específico para Nintendo 3DS"""
    
    def _create_yaml_for_game(self, game_slug: str, rom_path: str, timestamp: int, **kwargs) -> str:
        """Crea YAML específico para Citra"""
        yaml_content = f"""game:
  exe: '{rom_path}'
  main_file: '{rom_path}'
citra:
  disable_runtime: true
system: {{}}
"""
        return self._create_lutris_yaml(game_slug, rom_path, timestamp, yaml_content)
