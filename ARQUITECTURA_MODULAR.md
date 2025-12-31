# Arquitectura Modular - Lutris ROM Manager

## Resumen de la Refactorización

La aplicación ha sido completamente refactorizada con una **arquitectura modular** donde cada plataforma/consola es un módulo independiente con su propia lógica de inyección y descarga de metadatos.

---

## Nueva Estructura

```
lutris_rom_manager/
├── core/
│   ├── __init__.py
│   ├── config_manager.py         # Gestión de configuración (sin cambios)
│   ├── lutris_detector.py        # Detección Flatpak/Native (sin cambios)
│   ├── base_injector.py          # 🆕 Clase base para inyectores
│   └── base_metadata.py          # 🆕 Clase base para metadatos
│
├── platforms/                     # 🆕 Módulo de plataformas
│   ├── __init__.py
│   ├── base_platform.py          # Interfaz abstracta
│   ├── registry.py               # Registro de plataformas
│   │
│   ├── nintendo_3ds/             # Módulo Nintendo 3DS
│   │   ├── __init__.py
│   │   ├── platform.py           # Configuración de la plataforma
│   │   ├── injector.py           # Inyector específico de 3DS
│   │   └── metadata.py           # Metadatos específicos de 3DS
│   │
│   ├── playstation_1/            # Módulo PlayStation 1
│   │   ├── __init__.py
│   │   ├── platform.py
│   │   ├── injector.py
│   │   └── metadata.py
│   │
│   ├── playstation_2/            # Módulo PlayStation 2
│   │   ├── __init__.py
│   │   ├── platform.py
│   │   ├── injector.py
│   │   └── metadata.py
│   │
│   ├── mame/                     # Módulo MAME (con scanner)
│   │   ├── __init__.py
│   │   ├── platform.py
│   │   ├── injector.py           # YAML con working_dir
│   │   ├── metadata.py
│   │   └── scanner.py            # 🌟 Scanner AppImage de MAME
│   │
│   └── wii_u/                    # Módulo Wii U
│       ├── __init__.py
│       ├── platform.py
│       ├── injector.py
│       └── metadata.py
│
├── gui/
│   ├── __init__.py
│   └── main_window.py            # ✏️ Actualizado para usar Registry
│
├── main.py
├── requirements.txt
└── launch.sh
```

---

## Componentes Clave

### 1. BasePlatform (Interfaz Abstracta)

Define la interfaz que todas las plataformas deben implementar:

```python
class BasePlatform(ABC):
    @abstractmethod
    def get_config(self) -> Dict
    
    @abstractmethod
    def get_injector(lutris_paths, rom_folder, progress_callback)
    
    @abstractmethod
    def get_metadata_downloader(lutris_paths, api_key, progress_callback)
    
    @abstractmethod
    def validate_rom_file(filename: str) -> bool
    
    @abstractmethod
    def get_display_info() -> Dict
```

### 2. PlatformRegistry

Registro centralizado que carga dinámicamente todas las plataformas:

```python
PlatformRegistry.initialize()

# Obtener todas las plataformas
platforms = PlatformRegistry.get_all_platforms()

# Obtener plataforma específica
platform = PlatformRegistry.get_platform('nintendo_3ds')

# Obtener nombres para GUI
names = PlatformRegistry.get_platform_names()
```

### 3. BaseInjector

Clase base con funcionalidad común para todos los inyectores:
- Limpieza de juegos antiguos
- Creación de archivos YAML
- Inserción en base de datos SQLite
- Manejo de extensiones personalizadas
- Callbacks de progreso

Cada plataforma solo implementa:
```python
def _create_yaml_for_game(self, game_slug, rom_path, timestamp, **kwargs):
    # YAML específico de la plataforma
    return config_id
```

### 4. BaseMetadataDownloader

Clase base con funcionalidad común para descargar metadatos:
- Búsqueda en SteamGridDB
- Descarga de covers, banners, iconos
- Conversión de formatos
- Actualización de base de datos
- Manejo de rate limiting

Cada plataforma puede personalizar:
- Correcciones manuales de nombres
- Candidatos de búsqueda
- Limpieza de nombres

---

## Ejemplo: Agregar Nueva Plataforma

Para agregar soporte para **Nintendo Switch**:

### 1. Crear estructura de carpetas
```bash
mkdir platforms/nintendo_switch
```

### 2. Crear `platform.py`
```python
from ..base_platform import BasePlatform
from .injector import SwitchInjector
from .metadata import SwitchMetadata

class NintendoSwitchPlatform(BasePlatform):
    def get_config(self) -> dict:
        return {
            'runner': 'yuzu',  # o ryujinx
            'platform_name': 'Nintendo Switch',
            'extensions': ['.nsp', '.xci', '.nca'],
            'has_special_features': False,
            'disable_runtime': False
        }
    
    def get_injector(self, lutris_paths, rom_folder, progress_callback=None):
        return SwitchInjector(lutris_paths, self.get_config(), 
                             rom_folder, progress_callback)
    
    def get_metadata_downloader(self, lutris_paths, api_key, progress_callback=None):
        return SwitchMetadata(lutris_paths, api_key, 'yuzu', progress_callback)
    
    def validate_rom_file(self, filename: str) -> bool:
        return any(filename.lower().endswith(ext) 
                  for ext in self.get_config()['extensions'])
    
    def get_display_info(self) -> dict:
        return {
            'name': 'Nintendo Switch',
            'runner': 'Yuzu',
            'icon': '🎮',
            'extensions': '.nsp, .xci, .nca'
        }
```

### 3. Crear `injector.py`
```python
from core.base_injector import BaseInjector

class SwitchInjector(BaseInjector):
    def _create_yaml_for_game(self, game_slug, rom_path, timestamp, **kwargs):
        yaml_content = f"""game:
  main_file: '{rom_path}'
system: {{}}
"""
        return self._create_lutris_yaml(game_slug, rom_path, timestamp, yaml_content)
```

### 4. Crear `metadata.py`
```python
from core.base_metadata import BaseMetadataDownloader

class SwitchMetadata(BaseMetadataDownloader):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.manual_fixes = {
            'The_Legend_of_Zelda_BOTW': 'The Legend of Zelda Breath of the Wild',
            'Super_Mario_Odyssey': 'Super Mario Odyssey'
        }
```

### 5. Crear `__init__.py`
```python
from .platform import NintendoSwitchPlatform
__all__ = ['NintendoSwitchPlatform']
```

### 6. Registrar en `registry.py`
```python
from .nintendo_switch import NintendoSwitchPlatform

cls._register_platform('nintendo_switch', NintendoSwitchPlatform())
```

**¡Listo!** La nueva plataforma aparecerá automáticamente en la GUI.

---

## Ventajas de la Nueva Arquitectura

### ✅ **Modularidad**
- Cada consola es independiente
- Fácil agregar/remover plataformas
- Sin afectar código existente

### ✅ **Escalabilidad**
- Agregar Switch, GameCube, DS, etc. es trivial
- Cada módulo puede tener features específicos

### ✅ **Mantenibilidad**
- Código organizado por responsabilidad
- Fácil encontrar bugs
- Testing más simple

### ✅ **Reutilización**
- Lógica común en clases base
- Solo implementar diferencias
- Menos código duplicado

### ✅ **Flexibilidad**
- MAME tiene scanner especial
- Otras plataformas pueden tener features únicos
- Extensiones personalizables por plataforma

---

## Casos Especiales

### MAME con Scanner

MAME requiere features especiales:

1. **YAML con working_dir**: El injector genera configuración especial
2. **Scanner AppImage**: Usa el ejecutable MAME para obtener nombres reales
3. **Nombres de archivo**: Los ROMs usan códigos, el scanner los traduce

```python
# GUI detecta MAME y muestra opciones adicionales
if platform_id == "mame" and self.use_mame_scanner_var.get():
    from platforms.mame.scanner import MAMEScanner
    scanner = MAMEScanner(mame_path)
    game_map = scanner.scan_roms(rom_folder)
    kwargs['game_map'] = game_map
```

### Extensiones Personalizables

Cada plataforma define sus extensiones, pero el usuario puede filtrar:

```python
# En la GUI
ext_options = ["Todas las extensiones"] + extensions
# Usuario elige .chd solamente, o todas
```

---

## Flujo de Ejecución

### 1. Inicialización
```
main.py
  └─> MainWindow
       └─> PlatformRegistry.initialize()
            └─> Carga todas las plataformas
```

### 2. Selección de Plataforma
```
Usuario selecciona "Nintendo 3DS"
  └─> _on_platform_changed()
       └─> PlatformRegistry.get_platform('nintendo_3ds')
            └─> Carga configuración
            └─> Actualiza GUI (extensiones, opciones)
```

### 3. Inyección
```
Usuario hace clic en "Inyectar ROMs"
  └─> _process_thread('inject')
       └─> platform.get_injector(...)
            └─> Nintendo3DSInjector
                 └─> inject_roms()
                      └─> _create_yaml_for_game()  # Específico de 3DS
```

### 4. Metadatos
```
Usuario hace clic en "Descargar Metadatos"
  └─> _process_thread('metadata')
       └─> platform.get_metadata_downloader(...)
            └─> Nintendo3DSMetadata
                 └─> download_metadata()
                      └─> _get_search_candidates()  # Con fixes específicos
```

---

## Comparación Antes/Después

### Antes (Monolítico)

```
core/platforms.py  (300 líneas)
  ├─ PLATFORM_CONFIGS = {...}  # 5 plataformas hardcoded
  └─ get_platform_info()

core/rom_injector.py  (400 líneas)
  ├─ if runner == "citra": ...
  ├─ elif runner == "mame": ...
  └─ elif runner == "pcsx2": ...

core/metadata_downloader.py  (350 líneas)
  ├─ if runner == "citra": ...
  └─ MANUAL_FIXES = {...}  # Todas las plataformas mezcladas
```

**Problemas:**
- ❌ Difícil agregar plataformas
- ❌ Muchos if/elif
- ❌ Lógica mezclada
- ❌ Difícil testear

### Después (Modular)

```
platforms/
  ├─ base_platform.py  (35 líneas)
  ├─ registry.py  (60 líneas)
  │
  ├─ nintendo_3ds/
  │   ├─ platform.py  (50 líneas)
  │   ├─ injector.py  (20 líneas)
  │   └─ metadata.py  (25 líneas)
  │
  └─ [4 plataformas más...]

core/
  ├─ base_injector.py  (200 líneas) - Lógica común
  └─ base_metadata.py  (250 líneas) - Lógica común
```

**Ventajas:**
- ✅ Modular y organizado
- ✅ Sin condicionales
- ✅ Lógica separada
- ✅ Fácil testear
- ✅ Fácil extender

---

## Testing

Cada módulo puede testearse independientemente:

```python
# test_nintendo_3ds.py
from platforms.nintendo_3ds import Nintendo3DSPlatform

def test_3ds_config():
    platform = Nintendo3DSPlatform()
    config = platform.get_config()
    assert config['runner'] == 'citra'
    assert '.3ds' in config['extensions']

def test_3ds_injector():
    platform = Nintendo3DSPlatform()
    injector = platform.get_injector(paths, rom_folder)
    assert isinstance(injector, Nintendo3DSInjector)
```

---

## Conclusión

Esta refactorización transforma el código de **monolítico** a **modular**, facilitando:

1. **Mantenimiento**: Cada plataforma en su propio módulo
2. **Extensibilidad**: Agregar plataformas sin tocar código existente
3. **Testabilidad**: Probar cada módulo independientemente
4. **Claridad**: Separación clara de responsabilidades
5. **Escalabilidad**: De 5 a 50+ plataformas sin problemas

La aplicación ahora sigue principios SOLID:
- **S**ingle Responsibility
- **O**pen/Closed
- **L**iskov Substitution
- **I**nterface Segregation
- **D**ependency Inversion
