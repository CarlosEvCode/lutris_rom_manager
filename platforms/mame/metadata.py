"""
Descargador de metadatos para MAME
"""
from core.base_metadata import BaseMetadataDownloader
import sqlite3

class MAMEMetadata(BaseMetadataDownloader):
    """Descargador específico para MAME con soporte de scanner"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # MAME no tiene correcciones manuales normales
        # En su lugar usamos el scanner
        self.manual_fixes = {}
    
    def _get_search_candidates(self, slug: str, raw_name: str) -> list:
        """
        Para MAME, intentamos usar el nombre desde la base de datos primero
        (que puede haber sido poblado por el scanner)
        """
        candidates = []
        
        # Primero intentar el nombre de la DB (que puede venir del scanner)
        if raw_name and raw_name != slug:
            candidates.append(raw_name)
        
        # Luego nombre limpio
        clean_name = self._clean_name(slug)
        if clean_name not in candidates:
            candidates.append(clean_name)
        
        # Finalmente slug original
        if slug not in candidates:
            candidates.append(slug)
        
        return candidates
