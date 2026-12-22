"""
Ventana Principal del Lutris ROM Manager - Versión Modular
Sin emojis para compatibilidad con VirtualBox
"""
import customtkinter as ctk
import threading
from tkinter import filedialog
import tkinter.messagebox as mb
import os

from core.config_manager import ConfigManager
from core.lutris_detector import LutrisDetector
from platforms.registry import PlatformRegistry

# Configuración de tema
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class ConfigWindow(ctk.CTkToplevel):
    """Ventana de configuración"""
    
    def __init__(self, parent, config_manager):
        super().__init__(parent)
        
        self.config_manager = config_manager
        self.title("Configuracion")
        self.geometry("500x250")
        self.resizable(False, False)
        
        # Centrar ventana
        self.transient(parent)
        
        # API Key
        ctk.CTkLabel(
            self,
            text="SteamGridDB API Key:",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(padx=20, pady=(20, 5), anchor="w")
        
        self.api_key_var = ctk.StringVar(value=config_manager.get_api_key())
        
        api_frame = ctk.CTkFrame(self, fg_color="transparent")
        api_frame.pack(fill="x", padx=20, pady=5)
        
        self.api_entry = ctk.CTkEntry(
            api_frame,
            textvariable=self.api_key_var,
            placeholder_text="Ingresa tu API Key...",
            font=ctk.CTkFont(size=11),
            show="*"
        )
        self.api_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        ctk.CTkButton(
            api_frame,
            text="Mostrar",
            command=self._toggle_api_visibility,
            width=80
        ).pack(side="right")
        
        ctk.CTkLabel(
            self,
            text="Obten tu API Key en: steamgriddb.com/profile/preferences/api",
            font=ctk.CTkFont(size=10),
            text_color="gray"
        ).pack(padx=20, pady=5, anchor="w")
        
        # Botones
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=20, side="bottom")
        
        ctk.CTkButton(
            btn_frame,
            text="Guardar",
            command=self._save,
            width=100
        ).pack(side="right", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="Cancelar",
            command=self.destroy,
            width=100,
            fg_color="gray"
        ).pack(side="right", padx=5)
        
        # Esperar a que la ventana sea visible antes de grab_set
        self.wait_visibility()
        self.grab_set()
    
    def _toggle_api_visibility(self):
        """Alterna visibilidad del API key"""
        if self.api_entry.cget("show") == "*":
            self.api_entry.configure(show="")
        else:
            self.api_entry.configure(show="*")
    
    def _save(self):
        """Guarda la configuración"""
        api_key = self.api_key_var.get().strip()
        if api_key:
            self.config_manager.set_api_key(api_key)
            mb.showinfo("Exito", "Configuracion guardada correctamente")
            self.destroy()
        else:
            mb.showwarning("Advertencia", "Por favor ingresa una API Key valida")


class MainWindow(ctk.CTk):
    """Ventana principal"""
    
    def __init__(self):
        super().__init__()
        
        self.title("Lutris ROM Manager")
        self.geometry("900x750")
        self.minsize(800, 650)
        
        self.config_manager = ConfigManager()
        self.lutris_detector = None
        self.lutris_paths = None
        
        self.selected_platform = ctk.StringVar()
        self.rom_folder_var = ctk.StringVar()
        self.selected_extensions = ctk.StringVar()
        self.mame_path_var = ctk.StringVar(value=self.config_manager.get_mame_executable_path())
        self.clean_old_var = ctk.BooleanVar(value=True)
        self.use_mame_scanner_var = ctk.BooleanVar(value=False)
        self.recursive_search_var = ctk.BooleanVar(value=False)
        
        self.is_processing = False
        
        self._detect_lutris()
        if not self.lutris_paths:  # Si no se detectó Lutris, cerrar
            return
        
        self._create_ui()
        self._load_last_config()
    
    def _show_installation_dialog(self, installations):
        """Muestra diálogo para elegir instalación de Lutris"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Seleccionar Instalacion de Lutris")
        dialog.geometry("400x250")
        dialog.resizable(False, False)
        dialog.transient(self)
        
        # Centrar
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (400 // 2)
        y = (dialog.winfo_screenheight() // 2) - (250 // 2)
        dialog.geometry(f"400x250+{x}+{y}")
        
        result = {"selected": None}
        
        ctk.CTkLabel(
            dialog,
            text="Se encontraron multiples instalaciones de Lutris:",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(padx=20, pady=(20, 10))
        
        ctk.CTkLabel(
            dialog,
            text="Selecciona cual deseas usar:",
            font=ctk.CTkFont(size=11)
        ).pack(padx=20, pady=(0, 20))
        
        # Botones para cada instalación
        for mode, paths in installations.items():
            btn_text = f"{mode.upper()}\n{paths['db_path']}"
            ctk.CTkButton(
                dialog,
                text=btn_text,
                command=lambda m=mode: self._select_installation(dialog, result, m),
                height=50,
                font=ctk.CTkFont(size=11)
            ).pack(padx=20, pady=5, fill="x")
        
        dialog.wait_visibility()
        dialog.grab_set()
        dialog.wait_window()
        
        return result["selected"]
    
    def _select_installation(self, dialog, result, mode):
        """Callback al seleccionar instalación"""
        result["selected"] = mode
        dialog.destroy()
    
    def _detect_lutris(self):
        try:
            # Intentar detectar automáticamente
            self.lutris_detector = LutrisDetector(interactive=False)
            
            # Verificar si hay múltiples instalaciones
            installations = {}
            
            # Detectar Flatpak
            flatpak_db = os.path.expanduser("~/.var/app/net.lutris.Lutris/data/lutris/pga.db")
            if os.path.exists(flatpak_db):
                installations["flatpak"] = {"db_path": flatpak_db}
            
            # Detectar Nativa
            native_db = os.path.expanduser("~/.local/share/lutris/pga.db")
            if os.path.exists(native_db):
                installations["native"] = {"db_path": native_db}
            
            if not installations:
                mb.showerror("Error", "No se encontro ninguna instalacion de Lutris")
                self.lutris_paths = None
                self.destroy()
                return
            
            # Si hay múltiples instalaciones, mostrar diálogo
            selected_mode = None
            if len(installations) > 1:
                selected_mode = self._show_installation_dialog(installations)
                if not selected_mode:
                    self.lutris_paths = None
                    self.destroy()
                    return
            else:
                selected_mode = list(installations.keys())[0]
            
            # Configurar detector con modo seleccionado
            self.lutris_detector = LutrisDetector(interactive=False, force_mode=selected_mode)
            self.lutris_paths = self.lutris_detector.get_paths()
            self.config_manager.set_last_installation_mode(self.lutris_paths['mode'])
            
        except Exception as e:
            mb.showerror("Error", f"No se pudo detectar Lutris: {e}")
            self.lutris_paths = None
            self.destroy()
    
    def _create_ui(self):
        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            header_frame,
            text="Lutris ROM Manager",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(side="left")
        
        ctk.CTkLabel(
            header_frame,
            text=f"[{self.lutris_paths['mode']}]",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        ).pack(side="right", padx=(0, 10))
        
        ctk.CTkButton(
            header_frame,
            text="Config",
            command=self._open_config,
            width=80
        ).pack(side="right")
        
        # Container principal
        self.main_container = ctk.CTkScrollableFrame(self)
        self.main_container.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        
        # Sección 1: Plataforma
        platform_frame = ctk.CTkFrame(self.main_container)
        platform_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            platform_frame,
            text="1. Selecciona la Plataforma",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 5))
        
        # Obtener plataformas desde el registro
        PlatformRegistry.initialize()
        self.platform_names_map = PlatformRegistry.get_platform_names()
        platform_names = list(self.platform_names_map.values())
        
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
        
        # Sección 2: Carpeta
        rom_folder_frame = ctk.CTkFrame(self.main_container)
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
        
        ctk.CTkButton(
            folder_input_frame,
            text="Buscar",
            command=self._browse_folder,
            width=100
        ).pack(side="right")
        
        self.recursive_check = ctk.CTkCheckBox(
            rom_folder_frame,
            text = "Buscar en subcarpetas",
            variable=self.recursive_search_var,
            font=ctk.CTkFont(size=11)
        )

        # Sección 3: Extensiones
        ext_frame = ctk.CTkFrame(self.main_container)
        ext_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            ext_frame,
            text="3. Extensiones de Archivo",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 5))
        
        ext_inner_frame = ctk.CTkFrame(ext_frame, fg_color="transparent")
        ext_inner_frame.pack(fill="x", padx=15, pady=(5, 15))
        
        self.extensions_combo = ctk.CTkComboBox(
            ext_inner_frame,
            variable=self.selected_extensions,
            width=300,
            font=ctk.CTkFont(size=11),
            state="readonly"
        )
        self.extensions_combo.pack(side="left")
        
        ctk.CTkLabel(
            ext_inner_frame,
            text="(Selecciona que archivos buscar)",
            font=ctk.CTkFont(size=10),
            text_color="gray"
        ).pack(side="left", padx=(10, 0))
        
        # Sección 4: Opciones MAME
        self.special_options_frame = ctk.CTkFrame(self.main_container)
        self.special_options_frame.pack_forget()
        
        ctk.CTkLabel(
            self.special_options_frame,
            text="Opciones de MAME",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 5))
        
        self.mame_scanner_check = ctk.CTkCheckBox(
            self.special_options_frame,
            text="Usar MAME AppImage para detectar nombres reales",
            variable=self.use_mame_scanner_var,
            font=ctk.CTkFont(size=11)
        )
        self.mame_scanner_check.pack(anchor="w", padx=15, pady=(5, 10))
        
        mame_path_frame = ctk.CTkFrame(self.special_options_frame, fg_color="transparent")
        mame_path_frame.pack(fill="x", padx=15, pady=(0, 15))
        
        ctk.CTkLabel(
            mame_path_frame,
            text="Ruta del MAME AppImage:",
            font=ctk.CTkFont(size=11)
        ).pack(anchor="w", pady=(0, 5))
        
        mame_input_frame = ctk.CTkFrame(mame_path_frame, fg_color="transparent")
        mame_input_frame.pack(fill="x")
        
        self.mame_entry = ctk.CTkEntry(
            mame_input_frame,
            textvariable=self.mame_path_var,
            font=ctk.CTkFont(size=11)
        )
        self.mame_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        ctk.CTkButton(
            mame_input_frame,
            text="...",
            command=self._browse_mame,
            width=50
        ).pack(side="right")
        
        # Sección 5: Opciones
        self.options_frame = ctk.CTkFrame(self.main_container)
        self.options_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            self.options_frame,
            text="4. Opciones",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", padx=15, pady=(15, 5))
        
        self.clean_check = ctk.CTkCheckBox(
            self.options_frame,
            text="Limpiar juegos existentes antes de inyectar",
            variable=self.clean_old_var,
            font=ctk.CTkFont(size=11)
        )
        self.clean_check.pack(anchor="w", padx=15, pady=(5, 15))
        
        # Sección 6: Acciones
        actions_frame = ctk.CTkFrame(self.main_container)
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
        
        # Sección 7: Log
        log_frame = ctk.CTkFrame(self.main_container)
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
        
        # Inicializar plataforma por defecto
        if platform_names:
            self._on_platform_changed(platform_names[0])
        
        # Habilitar scroll con rueda del mouse
        self._setup_mousewheel()
        
        self._log("Listo. Selecciona plataforma y carpeta de ROMs.")
    
    def _setup_mousewheel(self):
        """Configura el scroll con rueda del mouse para el contenedor principal"""
        def _on_mousewheel(event):
            # Scroll del contenedor principal
            self.main_container._parent_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        
        # Bind global del evento de rueda del mouse
        self.bind_all("<MouseWheel>", _on_mousewheel)
        self.bind_all("<Button-4>", lambda e: self.main_container._parent_canvas.yview_scroll(-1, "units"))
        self.bind_all("<Button-5>", lambda e: self.main_container._parent_canvas.yview_scroll(1, "units"))
    
    def _enable_mousewheel_scroll(self, scrollable_frame):
        """Habilita scroll con rueda del mouse en el frame scrollable"""
        def _on_mousewheel(event):
            scrollable_frame._parent_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        def _bind_to_mousewheel(event):
            scrollable_frame._parent_canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        def _unbind_from_mousewheel(event):
            scrollable_frame._parent_canvas.unbind_all("<MouseWheel>")
        
        # Bind cuando el mouse entra al frame
        scrollable_frame.bind('<Enter>', _bind_to_mousewheel)
        scrollable_frame.bind('<Leave>', _unbind_from_mousewheel)
    
    def _open_config(self):
        ConfigWindow(self, self.config_manager)
    
    def _on_platform_changed(self, choice):
        """Cuando cambia la plataforma seleccionada"""
        # Buscar ID de plataforma
        platform_id = None
        for pid, name in self.platform_names_map.items():
            if name == choice:
                platform_id = pid
                break
        
        if not platform_id:
            return
        
        # Cargar última carpeta usada
        last_path = self.config_manager.get_last_rom_path(platform_id)
        if last_path and os.path.exists(last_path):
            self.rom_folder_var.set(last_path)
        
        # Obtener plataforma
        platform = PlatformRegistry.get_platform(platform_id)
        if not platform:
            return
        
        config = platform.get_config()
        extensions = config['extensions']
        
        # Actualizar combo de extensiones
        ext_options = ["Todas las extensiones"] + extensions
        self.extensions_combo.configure(values=ext_options)
        self.extensions_combo.set("Todas las extensiones")
        
        # Mostrar/ocultar opciones especiales (MAME)
        if config.get('has_special_features'):
            self.special_options_frame.pack(fill="x", pady=(0, 15), before=self.options_frame)
        else:
            self.special_options_frame.pack_forget()

        # Mostrar/ocultar busqueda recursiva (desaconsejado para MAME)
        if config.get("supports_recursive", True):
            self.recursive_check.pack(anchor="w", padx=15, pady=(0, 15))
        else:
            self.recursive_search_var.set(False)
            self.recursive_check.pack_forget()

    
    def _browse_folder(self):
        """Abre diálogo nativo del sistema para seleccionar carpeta"""
        print("[DEBUG] _browse_folder() llamado - Boton presionado")
        folder = self._native_folder_dialog()
        print(f"[DEBUG] _native_folder_dialog() retorno: '{folder}'")
        if folder:
            self.rom_folder_var.set(folder)
    
    def _native_folder_dialog(self):
        """Intenta usar diálogo nativo del sistema, fallback a tkinter"""
        import subprocess
        import os
        import shutil
        
        print("[DEBUG] _native_folder_dialog() iniciado")
        
        # Crear entorno limpio para comandos nativos (sin LD_LIBRARY_PATH del AppImage)
        clean_env = os.environ.copy()
        # Remover variables que pueden causar conflictos con bibliotecas del sistema
        for var in ['LD_LIBRARY_PATH', 'PYTHONHOME', 'PYTHONPATH']:
            if var in clean_env:
                print(f"[DEBUG] Removiendo {var} del entorno: {clean_env[var]}")
                del clean_env[var]
        
        # Variable para controlar si algún comando nativo funcionó
        native_dialog_attempted = False
        
        # Verificar si zenity existe y intentar usarlo (GNOME/GTK)
        zenity_path = shutil.which('zenity')
        print(f"[DEBUG] shutil.which('zenity') = {zenity_path}")
        if zenity_path:
            print(f"[DEBUG] Zenity encontrado: {zenity_path}")
            try:
                print("[DEBUG] Ejecutando subprocess.run(['zenity', ...]) con entorno limpio")
                result = subprocess.run(
                    ['zenity', '--file-selection', '--directory', '--title=Selecciona carpeta de ROMs'],
                    capture_output=True,
                    text=True,
                    timeout=60,
                    env=clean_env
                )
                native_dialog_attempted = True
                print(f"[DEBUG] zenity retorno: returncode={result.returncode}, stdout='{result.stdout}', stderr='{result.stderr}'")
                # Retornar resultado (vacío si usuario canceló)
                return result.stdout.strip()
            except subprocess.TimeoutExpired:
                print("[DEBUG] zenity timeout")
                pass
            except Exception as e:
                print(f"[DEBUG] zenity exception: {e}")
                pass
        else:
            print("[DEBUG] Zenity no encontrado en el sistema")
        
        # Verificar si kdialog existe y intentar usarlo (KDE)
        kdialog_path = shutil.which('kdialog')
        print(f"[DEBUG] shutil.which('kdialog') = {kdialog_path}")
        if kdialog_path:
            print(f"[DEBUG] Kdialog encontrado: {kdialog_path}")
            try:
                print("[DEBUG] Ejecutando subprocess.run(['kdialog', ...]) con entorno limpio")
                result = subprocess.run(
                    ['kdialog', '--getexistingdirectory', os.path.expanduser('~'), '--title', 'Selecciona carpeta de ROMs'],
                    capture_output=True,
                    text=True,
                    timeout=60,
                    env=clean_env
                )
                native_dialog_attempted = True
                print(f"[DEBUG] kdialog retorno: returncode={result.returncode}, stdout='{result.stdout}', stderr='{result.stderr}'")
                # Retornar resultado (vacío si usuario canceló)
                return result.stdout.strip()
            except subprocess.TimeoutExpired:
                print("[DEBUG] kdialog timeout")
                pass
            except Exception as e:
                print(f"[DEBUG] kdialog exception: {e}")
                pass
        else:
            print("[DEBUG] Kdialog no encontrado en el sistema")
        
        # Si se intentó un diálogo nativo pero no se completó, o no existen comandos nativos
        # usar fallback de tkinter
        print("[DEBUG] Usando fallback tkinter")
        return filedialog.askdirectory(title="Selecciona la carpeta de ROMs")
    
    def _browse_mame(self):
        """Abre diálogo nativo del sistema para seleccionar archivo MAME"""
        print("[DEBUG] _browse_mame() llamado - Boton presionado")
        file = self._native_file_dialog()
        print(f"[DEBUG] _native_file_dialog() retorno: '{file}'")
        if file:
            self.mame_path_var.set(file)
            self.config_manager.set_mame_executable_path(file)
    
    def _native_file_dialog(self):
        """Intenta usar diálogo nativo del sistema para archivos, fallback a tkinter"""
        import subprocess
        import os
        import shutil
        
        # Crear entorno limpio para comandos nativos (sin LD_LIBRARY_PATH del AppImage)
        clean_env = os.environ.copy()
        # Remover variables que pueden causar conflictos con bibliotecas del sistema
        for var in ['LD_LIBRARY_PATH', 'PYTHONHOME', 'PYTHONPATH']:
            if var in clean_env:
                del clean_env[var]
        
        # Variable para controlar si algún comando nativo funcionó
        native_dialog_attempted = False
        
        # Verificar si zenity existe y intentar usarlo (GNOME/GTK)
        zenity_path = shutil.which('zenity')
        if zenity_path:
            try:
                result = subprocess.run(
                    ['zenity', '--file-selection', '--title=Selecciona MAME AppImage'],
                    capture_output=True,
                    text=True,
                    timeout=60,
                    env=clean_env
                )
                native_dialog_attempted = True
                # Retornar resultado (vacío si usuario canceló)
                return result.stdout.strip()
            except subprocess.TimeoutExpired:
                pass
            except Exception as e:
                pass
        
        # Verificar si kdialog existe y intentar usarlo (KDE)
        kdialog_path = shutil.which('kdialog')
        if kdialog_path:
            try:
                result = subprocess.run(
                    ['kdialog', '--getopenfilename', os.path.expanduser('~'), '*.AppImage *.* |All Files'],
                    capture_output=True,
                    text=True,
                    timeout=60,
                    env=clean_env
                )
                native_dialog_attempted = True
                # Retornar resultado (vacío si usuario canceló)
                return result.stdout.strip()
            except subprocess.TimeoutExpired:
                pass
            except Exception as e:
                pass
        
        # Si no existen comandos nativos o fallaron, usar fallback de tkinter
        return filedialog.askopenfilename(
            title="Selecciona MAME",
            filetypes=[("AppImage", "*.AppImage"), ("Ejecutables", "mame"), ("Todos", "*.*")]
        )
    
    def _load_last_config(self):
        pass
    
    def _log(self, message, progress=None):
        # Escribir en terminal para debugging
        print(message)
        
        self.log_text.configure(state="normal")
        self.log_text.insert("end", f"{message}\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")
        
        if progress is not None:
            self.progress_bar.set(progress / 100.0)
        
        self.update_idletasks()
    
    def _clear_log(self):
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")
        self.progress_bar.set(0)
    
    def _set_buttons_state(self, state):
        self.inject_btn.configure(state=state)
        self.metadata_btn.configure(state=state)
        self.full_btn.configure(state=state)
    
    def _validate_inputs(self, action):
        if not self.selected_platform.get():
            mb.showerror("Error", "Selecciona una plataforma")
            return False
        
        if action in ["inject", "full"]:
            rom_folder = self.rom_folder_var.get().strip()
            if not rom_folder:
                mb.showerror("Error", "Selecciona carpeta de ROMs")
                return False
            if not os.path.exists(rom_folder):
                mb.showerror("Error", f"No existe: {rom_folder}")
                return False
        
        if action in ["metadata", "full"]:
            api_key = self.config_manager.get_api_key()
            if not api_key:
                mb.showerror("Error", "Configura API Key en Config")
                return False
        
        return True
    
    def _get_platform_id(self):
        """Obtiene ID de plataforma desde el nombre seleccionado"""
        selected_name = self.selected_platform.get()
        for pid, name in self.platform_names_map.items():
            if name == selected_name:
                return pid
        return None
    
    def _get_selected_extensions(self):
        """Obtiene extensiones seleccionadas"""
        selected = self.selected_extensions.get()
        if selected == "Todas las extensiones":
            return None
        else:
            return [selected]
    
    def _start_process(self, action):
        """Inicia el proceso seleccionado"""
        if self.is_processing:
            mb.showwarning("Procesando", "Ya hay proceso en ejecucion")
            return
        
        if not self._validate_inputs(action):
            return
        
        if action in ["inject", "full"] and self.clean_old_var.get():
            platform_id = self._get_platform_id()
            platform = PlatformRegistry.get_platform(platform_id)
            config = platform.get_config() if platform else {}
            runner_name = config.get('runner', 'desconocido')
            
            response = mb.askyesno(
                "Confirmar",
                f"Eliminar TODOS los juegos del runner '{runner_name}'?\n\nNo se puede deshacer."
            )
            if not response:
                return
        
        self._clear_log()
        self._set_buttons_state("disabled")
        self.is_processing = True
        
        thread = threading.Thread(target=self._process_thread, args=(action,), daemon=True)
        thread.start()
    
    def _process_thread(self, action):
        """Hilo de procesamiento usando plataformas modulares"""
        try:
            platform_id = self._get_platform_id()
            rom_folder = self.rom_folder_var.get().strip()
            api_key = self.config_manager.get_api_key()
            clean_old = self.clean_old_var.get()
            custom_extensions = self._get_selected_extensions()
            
            if rom_folder:
                self.config_manager.set_last_rom_path(platform_id, rom_folder)
            
            # Obtener plataforma
            platform = PlatformRegistry.get_platform(platform_id)
            if not platform:
                raise Exception(f"Plataforma '{platform_id}' no encontrada")
            
            # INYECCIÓN
            if action in ["inject", "full"]:
                self._log("=== INYECTANDO ROMS ===\n")
                
                # Obtener inyector de la plataforma
                injector = platform.get_injector(
                    lutris_paths=self.lutris_paths,
                    rom_folder=rom_folder,
                    progress_callback=self._log
                )
                
                # Configuración especial para MAME
                kwargs = {'recursive': self.recursive_search_var.get()}
                if platform_id == "mame" and self.use_mame_scanner_var.get():
                    mame_path = self.mame_path_var.get()
                    if mame_path and os.path.exists(mame_path):
                        try:
                            from platforms.mame.scanner import MAMEScanner
                            scanner = MAMEScanner(mame_path)
                            self._log("Escaneando ROMs con MAME...")
                            game_map = scanner.scan_roms(rom_folder)
                            kwargs['game_map'] = game_map
                            self._log(f"Scanner encontro {len(game_map)} juegos\n")
                        except Exception as e:
                            self._log(f"Error en scanner MAME: {e}\n")
                
                count_inject, error_inject = injector.inject_roms(
                    clean_old=clean_old,
                    custom_extensions=custom_extensions,
                    **kwargs
                )
                
                if error_inject:
                    self._log(f"\nAdvertencias:\n{error_inject}")
                
                self._log(f"\nInyeccion: {count_inject} juegos\n")
                
                if action == "inject":
                    mb.showinfo("Completado", f"Se inyectaron {count_inject} juegos")
            
            # METADATOS
            if action in ["metadata", "full"]:
                self._log("=== DESCARGANDO METADATOS ===\n")
                
                # Obtener descargador de metadatos de la plataforma
                downloader = platform.get_metadata_downloader(
                    lutris_paths=self.lutris_paths,
                    api_key=api_key,
                    progress_callback=self._log
                )
                
                skip_existing = (action == "metadata")
                count_meta, error_meta = downloader.download_metadata(skip_existing=skip_existing)
                
                if error_meta:
                    self._log(f"\nError:\n{error_meta}")
                
                self._log(f"\nMetadatos: {count_meta} juegos actualizados\n")
                
                if action == "metadata":
                    mb.showinfo("Completado", f"Metadatos para {count_meta} juegos")
                elif action == "full":
                    self._log(f"\nPROCESO COMPLETO!")
                    self._log(f"  {count_inject} juegos inyectados")
                    self._log(f"  {count_meta} con metadatos")
                    mb.showinfo(
                        "Completado",
                        f"Proceso completo:\n\n{count_inject} inyectados\n{count_meta} con metadatos"
                    )
        
        except Exception as e:
            self._log(f"\nERROR: {str(e)}")
            mb.showerror("Error", f"Ocurrio un error:\n\n{str(e)}")
        
        finally:
            self.is_processing = False
            self._set_buttons_state("normal")


def run_app():
    app = MainWindow()
    app.mainloop()
