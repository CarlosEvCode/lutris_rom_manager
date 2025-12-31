"""
Descargador de metadatos para PlayStation 1
"""
from core.base_metadata import BaseMetadataDownloader

class PlayStation1Metadata(BaseMetadataDownloader):
    """Descargador específico para PlayStation 1"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Correcciones manuales específicas de PS1
        self.manual_fixes = {
            'Crash_Bandicoot': 'Crash Bandicoot',
            'Final_Fantasy_VII': 'Final Fantasy VII',
            'Metal_Gear_Solid': 'Metal Gear Solid',
            'Resident_Evil_2': 'Resident Evil 2',
            'Tekken_3': 'Tekken 3'
        }
