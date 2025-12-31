"""
Ventana Principal del Lutris ROM Manager
Interfaz gráfica con CustomTkinter
"""
import customtkinter as ctk
import threading
from tkinter import filedialog, messagebox
import os

from core.config_manager import ConfigManager
from core.lutris_detector import LutrisDetector
from core.platforms import get_all_platforms, get_platform_info
from core.rom_injector import ROMInjector
from core.metadata_downloader import MetadataDownloader

# Configuración de tema
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class MainWindow(ctk.CTk):
    """Ventana principal de la aplicación"""
    
    def __init__(self):
        super().__init__()
        
        # Configuración de la ventana
        self.title("Lutris ROM Manager")
        self.geometry("900x700")
        self.minsize(800, 600)
        
        # Managers
        self.config_manager = ConfigManager()
        self.lutris_detector = None
        self.lutris_paths = None
        
        # Variables
        self.selected_platform = ctk.StringVar()
        self.rom_folder_var = ctk.StringVar()
        self.api_key_var = ctk.StringVar(value=self.config_manager.get_api_key())
        self.mame_path_var = ctk.StringVar(value=self.config_manager.get_mame_executable_path())
        self.clean_old_var = ctk.BooleanVar(value=True)
        self.use_mame_scanner_var = ctk.BooleanVar(value=False)
        
        # Estado
        self.is_processing = False
        
        # Detectar Lutris
        self._detect_lutris()
        
        # Crear UI
        self._create_ui()
        
        # Cargar última configuración
        self._load_last_config()
    
    def _detect_lutris(self):
        """Detecta la instalación de Lutris"""
        try:
            self.lutris_detector = LutrisDetector(interactive=False)
            self.lutris_paths = self.lutris_detector.get_paths()
            
            # Guardar modo detectado
            self.config_manager.set_last_installation_mode(self.lutris_paths['mode'])
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo detectar Lutris:\n{e}")
            self.destroy()
    
    def _create_ui(self):
        """Crea la interfaz de usuario"""
        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=10)
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="Lutris ROM Manager",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(side="left")
        
        # Info de Lutris detectado
        mode_text = f"[{self.lutris_paths['mode']}]"
        mode_label = ctk.CTkLabel(
            header_frame,
            text=mode_text,
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        mode_label.pack(side="right")
        
        # Container principal con scroll
        main_container = ctk.CTkScrollableFrame(self)
        main_container.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        
        # ===== SECCIÓN 1: Selección de Plataforma =====
        platform_frame = ctk.CTkFrame(main_container)
        platform_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            platform_frame,
            text="1. Selecciona la Plataforma",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 5))
        
        platforms = get_all_platforms()
        platform_names = [name for _, name in platforms]
        
        self.platform_combo = ctk.CTkComboBox(
            platform_frame,
            values=platform_names,
            variable=self.selected_platform,
            command=self._on_platform_changed,
            width=400,
            font=ctk.CTkFont(size=12)
        )
        self.platform_combo.pack(padx=15, pady=(5, 15))
        if platform_names:
            self.platform_combo.set(platform_names[0])
        
        # ===== SECCIÓN 2: Carpeta de ROMs =====
        rom_folder_frame = ctk.CTkFrame(main_container)
        rom_folder_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            rom_folder_frame,
            text="2. Carpeta de ROMs",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 5))
        
        folder_input_frame = ctk.CTkFrame(rom_folder_frame, fg_color="transparent")
        folder_input_frame.pack(fill="x", padx=15, pady=(5, 15))
        
        self.folder_entry = ctk.CTkEntry(
            folder_input_frame,
            textvariable=self.rom_folder_var,
            placeholder_text="Selecciona la carpeta con tus ROMs...",
            font=ctk.CTkFont(size=11)
        )
        self.folder_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        browse_btn = ctk.CTkButton(
            folder_input_frame,
            text="Buscar",
            command=self._browse_folder,
            width=100
        )
        browse_btn.pack(side="right")
        
        # ===== SECCIÓN 3: API Key =====
        api_frame = ctk.CTkFrame(main_container)
        api_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            api_frame,
            text="3. SteamGridDB API Key",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 5))
        
        api_input_frame = ctk.CTkFrame(api_frame, fg_color="transparent")
        api_input_frame.pack(fill="x", padx=15, pady=(5, 5))
        
        self.api_entry = ctk.CTkEntry(
            api_input_frame,
            textvariable=self.api_key_var,
            placeholder_text="Ingresa tu API Key de SteamGridDB...",
            font=ctk.CTkFont(size=11)
        )
        self.api_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        save_api_btn = ctk.CTkButton(
            api_input_frame,
            text="Guardar",
            command=self._save_api_key,
            width=100
        )
        save_api_btn.pack(side="right")
        
        api_help = ctk.CTkLabel(
            api_frame,
            text="Obtén tu API Key gratis en: https://www.steamgriddb.com/profile/preferences/api",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        )
        api_help.pack(anchor="w", padx=15, pady=(0, 15))
        
        # ===== SECCIÓN 4: Opciones Especiales (MAME) =====
        self.special_options_frame = ctk.CTkFrame(main_container)
        self.special_options_frame.pack(fill="x", pady=(0, 15))
        self.special_options_frame.pack_forget()  # Oculto por defecto
        
        ctk.CTkLabel(
            self.special_options_frame,
            text="Opciones Especiales de MAME",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 5))
        
        self.mame_scanner_check = ctk.CTkCheckBox(
            self.special_options_frame,
            text="Usar MAME para escanear nombres reales (más preciso)",
            variable=self.use_mame_scanner_var,
            font=ctk.CTkFont(size=11)
        )
        self.mame_scanner_check.pack(anchor="w", padx=15, pady=(5, 10))
        
        mame_path_frame = ctk.CTkFrame(self.special_options_frame, fg_color="transparent")
        mame_path_frame.pack(fill="x", padx=15, pady=(0, 15))
        
        ctk.CTkLabel(
            mame_path_frame,
            text="Ruta del ejecutable MAME:",
            font=ctk.CTkFont(size=12)
        ).pack(anchor="w", pady=(0, 5))
        
        mame_input_frame = ctk.CTkFrame(mame_path_frame, fg_color="transparent")
        mame_input_frame.pack(fill="x")
        
        self.mame_entry = ctk.CTkEntry(
            mame_input_frame,
            textvariable=self.mame_path_var,
            font=ctk.CTkFont(size=12)
        )
        self.mame_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        browse_mame_btn = ctk.CTkButton(
            mame_input_frame,
            text="...",
            command=self._browse_mame,
            width=50
        )
        browse_mame_btn.pack(side="right")
        
        # ===== SECCIÓN 5: Opciones =====
        options_frame = ctk.CTkFrame(main_container)
        options_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            options_frame,
            text="4. Opciones",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 5))
        
        self.clean_check = ctk.CTkCheckBox(
            options_frame,
            text="Limpiar juegos existentes de esta plataforma antes de inyectar",
            variable=self.clean_old_var,
            font=ctk.CTkFont(size=11)
        )
        self.clean_check.pack(anchor="w", padx=15, pady=(5, 15))
        
        # ===== SECCIÓN 6: Acciones =====
        actions_frame = ctk.CTkFrame(main_container)
        actions_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            actions_frame,
            text="5. Acciones",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 10))
        
        buttons_frame = ctk.CTkFrame(actions_frame, fg_color="transparent")
        buttons_frame.pack(fill="x", padx=15, pady=(0, 15))
        
        self.inject_btn = ctk.CTkButton(
            buttons_frame,
            text="Solo Inyectar ROMs",
            command=lambda: self._start_process("inject"),
            height=40,
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.inject_btn.pack(fill="x", pady=5)
        
        self.metadata_btn = ctk.CTkButton(
            buttons_frame,
            text="Solo Descargar Metadatos",
            command=lambda: self._start_process("metadata"),
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#1f538d"
        )
        self.metadata_btn.pack(fill="x", pady=5)
        
        self.full_btn = ctk.CTkButton(
            buttons_frame,
            text="Inyectar + Descargar Metadatos",
            command=lambda: self._start_process("full"),
            height=40,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#2d5016"
        )
        self.full_btn.pack(fill="x", pady=5)
        
        # ===== SECCIÓN 7: Log de Progreso =====
        log_frame = ctk.CTkFrame(main_container)
        log_frame.pack(fill="both", expand=True)
        
        ctk.CTkLabel(
            log_frame,
            text="Log de Actividad",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 5))
        
        self.progress_bar = ctk.CTkProgressBar(log_frame)
        self.progress_bar.pack(fill="x", padx=15, pady=(5, 10))
        self.progress_bar.set(0)
        
        self.log_text = ctk.CTkTextbox(
            log_frame,
            height=150,
            font=ctk.CTkFont(size=10, family="Courier")
        )
        self.log_text.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        self._log("Listo para comenzar. Selecciona una plataforma y carpeta de ROMs.")
    
    def _on_platform_changed(self, choice):
        """Callback cuando cambia la plataforma seleccionada"""
        # Cargar última ruta usada para esta plataforma
        platforms = get_all_platforms()
        platform_key = None
        for key, name in platforms:
            if name == choice:
                platform_key = key
                break
        
        if platform_key:
            # Cargar última ruta
            last_path = self.config_manager.get_last_rom_path(platform_key)
            if last_path and os.path.exists(last_path):
                self.rom_folder_var.set(last_path)
            
            # Mostrar opciones especiales si es MAME
            platform_info = get_platform_info(platform_key)
            if platform_info and platform_info.get('has_special_features'):
                self.special_options_frame.pack(fill="x", pady=(0, 15), before=self.log_text.master.master)
            else:
                self.special_options_frame.pack_forget()
    
    def _browse_folder(self):
        """Abre el diálogo para seleccionar carpeta"""
        folder = filedialog.askdirectory(title="Selecciona la carpeta de ROMs")
        if folder:
            self.rom_folder_var.set(folder)
    
    def _browse_mame(self):
        """Abre el diálogo para seleccionar ejecutable MAME"""
        file = filedialog.askopenfilename(
            title="Selecciona el ejecutable MAME",
            filetypes=[("Ejecutables", "*.AppImage mame"), ("Todos los archivos", "*.*")]
        )
        if file:
            self.mame_path_var.set(file)
            self.config_manager.set_mame_executable_path(file)
    
    def _show_error(self, message):
        """Muestra un diálogo de error sin emojis"""
        import tkinter.messagebox as mb
        mb.showerror("Error", message)
    
    def _show_info(self, message):
        """Muestra un diálogo de información sin emojis"""
        import tkinter.messagebox as mb
        mb.showinfo("Informacion", message)
    
    def _show_warning(self, message):
        """Muestra un diálogo de advertencia sin emojis"""
        import tkinter.messagebox as mb
        mb.showwarning("Advertencia", message)
    
    def _ask_question(self, message):
        """Muestra un diálogo de confirmación sin emojis"""
        import tkinter.messagebox as mb
        return mb.askyesno("Confirmar", message)
    
    def _save_api_key(self):
        """Guarda la API Key"""
        api_key = self.api_key_var.get().strip()
        if api_key:
            self.config_manager.set_api_key(api_key)
            self._log("API Key guardada correctamente")
            self._show_info("API Key guardada correctamente")
        else:
            self._show_warning("Por favor ingresa una API Key valida")
    
    def _load_last_config(self):
        """Carga la última configuración usada"""
        # La API key ya se carga en __init__
        pass
    
    def _log(self, message, progress=None):
        """Agrega un mensaje al log"""
        self.log_text.configure(state="normal")
        self.log_text.insert("end", f"{message}\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")
        
        if progress is not None:
            self.progress_bar.set(progress / 100.0)
        
        self.update_idletasks()
    
    def _clear_log(self):
        """Limpia el log"""
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")
        self.progress_bar.set(0)
    
    def _set_buttons_state(self, state):
        """Habilita o deshabilita los botones"""
        self.inject_btn.configure(state=state)
        self.metadata_btn.configure(state=state)
        self.full_btn.configure(state=state)
    
    def _validate_inputs(self, action):
        """Valida las entradas antes de procesar"""
        # Validar plataforma
        if not self.selected_platform.get():
            self._show_error("Por favor selecciona una plataforma")
            return False
        
        # Validar carpeta de ROMs (solo para inyección)
        if action in ["inject", "full"]:
            rom_folder = self.rom_folder_var.get().strip()
            if not rom_folder:
                self._show_error("Por favor selecciona una carpeta de ROMs")
                return False
            if not os.path.exists(rom_folder):
                self._show_error(f"La carpeta no existe: {rom_folder}")
                return False
        
        # Validar API Key (solo para metadatos)
        if action in ["metadata", "full"]:
            api_key = self.api_key_var.get().strip()
            if not api_key:
                self._show_error("Por favor configura tu API Key de SteamGridDB")
                return False
        
        return True
    
    def _get_platform_key(self):
        """Obtiene la key de la plataforma seleccionada"""
        selected_name = self.selected_platform.get()
        platforms = get_all_platforms()
        for key, name in platforms:
            if name == selected_name:
                return key
        return None
    
    def _start_process(self, action):
        """Inicia el proceso en un thread separado"""
        if self.is_processing:
            messagebox.showwarning("Procesando", "Ya hay un proceso en ejecución")
            return
        
        if not self._validate_inputs(action):
            return
        
        # Confirmar si va a limpiar juegos
        if action in ["inject", "full"] and self.clean_old_var.get():
            platform_key = self._get_platform_key()
            platform_info = get_platform_info(platform_key)
            runner_name = platform_info['runner'] if platform_info else "desconocido"
            
            response = self._ask_question(
                f"Estas seguro de que deseas eliminar TODOS los juegos existentes del runner '{runner_name}'?\n\n"
                "Esta accion no se puede deshacer."
            )
            if not response:
                return
        
        self._clear_log()
        self._set_buttons_state("disabled")
        self.is_processing = True
        
        # Ejecutar en thread separado
        thread = threading.Thread(target=self._process_thread, args=(action,), daemon=True)
        thread.start()
    
    def _process_thread(self, action):
        """Thread que ejecuta el proceso"""
        try:
            platform_key = self._get_platform_key()
            rom_folder = self.rom_folder_var.get().strip()
            api_key = self.api_key_var.get().strip()
            clean_old = self.clean_old_var.get()
            
            # Guardar configuración
            if rom_folder:
                self.config_manager.set_last_rom_path(platform_key, rom_folder)
            if api_key:
                self.config_manager.set_api_key(api_key)
            
            platform_info = get_platform_info(platform_key)
            runner = platform_info['runner']
            
            # Configuración especial para MAME
            special_config = None
            if platform_key == "mame" and self.use_mame_scanner_var.get():
                special_config = {
                    "working_dir": True,
                    "mame_path": self.mame_path_var.get()
                }
            
            # ACCIÓN: Solo Inyectar
            if action == "inject":
                injector = ROMInjector(
                    self.lutris_paths,
                    platform_key,
                    rom_folder,
                    progress_callback=self._log
                )
                count, error = injector.inject_roms(clean_old=clean_old, special_config=special_config)
                
                if error:
                    self._log(f"\nAdvertencia:\n{error}")
                
                self._log(f"\nProceso completado: {count} juegos inyectados")
                self._show_info(f"Se inyectaron {count} juegos correctamente")
            
            # ACCIÓN: Solo Metadatos
            elif action == "metadata":
                downloader = MetadataDownloader(
                    self.lutris_paths,
                    api_key,
                    runner,
                    progress_callback=self._log
                )
                count, error = downloader.download_metadata(skip_existing=True)
                
                if error:
                    self._log(f"\nError:\n{error}")
                else:
                    self._log(f"\nProceso completado: {count} juegos actualizados")
                    self._show_info(f"Se descargaron metadatos para {count} juegos")
            
            # ACCIÓN: Completo
            elif action == "full":
                # Paso 1: Inyectar ROMs
                self._log("=== PASO 1: INYECTANDO ROMS ===\n")
                injector = ROMInjector(
                    self.lutris_paths,
                    platform_key,
                    rom_folder,
                    progress_callback=self._log
                )
                count_inject, error_inject = injector.inject_roms(clean_old=clean_old, special_config=special_config)
                
                if error_inject:
                    self._log(f"\nAdvertencias en inyeccion:\n{error_inject}")
                
                self._log(f"\nInyeccion completada: {count_inject} juegos\n")
                
                # Paso 2: Descargar Metadatos
                self._log("=== PASO 2: DESCARGANDO METADATOS ===\n")
                downloader = MetadataDownloader(
                    self.lutris_paths,
                    api_key,
                    runner,
                    progress_callback=self._log
                )
                count_meta, error_meta = downloader.download_metadata(skip_existing=False)
                
                if error_meta:
                    self._log(f"\nError en metadatos:\n{error_meta}")
                
                self._log(f"\nPROCESO COMPLETO!")
                self._log(f"   {count_inject} juegos inyectados")
                self._log(f"   {count_meta} juegos con metadatos")
                
                self._show_info(
                    f"Proceso completo:\n\n"
                    f"{count_inject} juegos inyectados\n"
                    f"{count_meta} con metadatos descargados"
                )
        
        except Exception as e:
            self._log(f"\nERROR: {str(e)}")
            self._show_error(f"Ocurrio un error:\n\n{str(e)}")
        
        finally:
            self.is_processing = False
            self._set_buttons_state("normal")


def run_app():
    """Función principal para ejecutar la aplicación"""
    app = MainWindow()
    app.mainloop()
