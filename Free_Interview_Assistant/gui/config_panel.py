import tkinter as tk
from tkinter import ttk, messagebox

from gui.file_loader import FileLoaderFrame


class ConfigPanel(ttk.Notebook):
    """Панель настроек с вкладками"""
    
    def __init__(self, parent, config_manager, **kwargs):
        super().__init__(parent, **kwargs)
        self.config = config_manager
        
        # Вкладка 1: Провайдер
        self.provider_frame = ProviderFrame(self, config_manager)
        self.add(self.provider_frame, text="🤖 LLM Провайдер")
        
        # Вкладка 2: Промпт
        self.file_frame = FileLoaderFrame(self, config_manager)
        self.add(self.file_frame, text="📄 Промпт")
        
        # Вкладка 3: Аудио
        self.audio_frame = AudioFrame(self, config_manager)
        self.add(self.audio_frame, text="🎤 Аудио")
    
    def save_all(self):
        """Сохранение всех настроек"""
        self.provider_frame.apply_config()
        self.audio_frame.apply_config()
        
        errors = self.config.validate()
        if errors:
            messagebox.showerror("Ошибка конфигурации", "\n".join(errors))
            return False
        
        self.config.save()
        return True


class ProviderFrame(ttk.Frame):
    """Выбор между OpenRouter и локальной моделью"""
    
    def __init__(self, parent, config_manager, **kwargs):
        super().__init__(parent, **kwargs)
        self.config = config_manager
        
        self.provider_var = tk.StringVar(value=config_manager.config.provider_type)
        
        self._create_widgets()
        self._toggle_fields()
    
    def _create_widgets(self):
        ttk.Label(self, text="Выберите источник модели:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(10, 5))
        
        ttk.Radiobutton(
            self, 
            text="🖥️ Локальная модель (Ollama/LM Studio)", 
            variable=self.provider_var, 
            value="local",
            command=self._toggle_fields
        ).pack(anchor="w", padx=10)
        
        ttk.Radiobutton(
            self, 
            text="☁️ OpenRouter (облако)", 
            variable=self.provider_var, 
            value="openrouter",
            command=self._toggle_fields
        ).pack(anchor="w", padx=10, pady=(5, 15))
        
        # Локальная модель
        self.local_frame = ttk.LabelFrame(self, text="Настройки локальной модели")
        self.local_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(self.local_frame, text="Base URL:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.local_url_var = tk.StringVar(value=self.config.config.local_base_url)
        ttk.Entry(self.local_frame, textvariable=self.local_url_var).grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        
        ttk.Label(self.local_frame, text="Модель:").grid(row=1, column=0, sticky="w", padx=5, pady=2)
        self.local_model_var = tk.StringVar(value=self.config.config.local_model)
        ttk.Entry(self.local_frame, textvariable=self.local_model_var).grid(row=1, column=1, sticky="ew", padx=5, pady=2)
        
        self.local_frame.columnconfigure(1, weight=1)
        
        ttk.Button(self.local_frame, text="🔍 Проверить подключение", command=self._test_local).grid(row=2, column=0, columnspan=2, pady=10)
        
        # OpenRouter
        self.cloud_frame = ttk.LabelFrame(self, text="Настройки OpenRouter")
        self.cloud_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(self.cloud_frame, text="API Key:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.api_key_var = tk.StringVar(value=self.config.config.openrouter_key)
        self.api_entry = ttk.Entry(self.cloud_frame, textvariable=self.api_key_var, show="•", width=40)
        self.api_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        
        self.show_key_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(self.cloud_frame, text="Показать", variable=self.show_key_var, command=self._toggle_key_visibility).grid(row=0, column=2)
        
        ttk.Label(self.cloud_frame, text="Модель:").grid(row=1, column=0, sticky="w", padx=5, pady=2)
        self.cloud_model_var = tk.StringVar(value=self.config.config.openrouter_model)
        ttk.Combobox(self.cloud_frame, textvariable=self.cloud_model_var, values=[
            "arcee-ai/trinity-mini:free",
            "meta-llama/llama-3.1-8b-instruct:free",
        ]).grid(row=1, column=1, sticky="ew", padx=5, pady=2)
        
        self.cloud_frame.columnconfigure(1, weight=1)
        
        # Инфо
        info = ttk.LabelFrame(self, text="ℹ️ Информация")
        info.pack(fill="x", padx=5, pady=10)
        ttk.Label(info, text="Локальная = бесплатно, offline, нужен Ollama\nOpenRouter = облако, нужен ключ", justify="left").pack(padx=5, pady=5)
    
    def _toggle_fields(self):
        is_local = self.provider_var.get() == "local"
        
        for child in self.local_frame.winfo_children():
            child.configure(state="normal" if is_local else "disabled")
        
        for child in self.cloud_frame.winfo_children():
            child.configure(state="disabled" if is_local else "normal")
    
    def _toggle_key_visibility(self):
        self.api_entry.configure(show="" if self.show_key_var.get() else "•")
    
    def _test_local(self):
        import urllib.request
        url = self.local_url_var.get()
        try:
            req = urllib.request.Request(f"{url}/api/tags", method="GET")
            with urllib.request.urlopen(req, timeout=5) as response:
                if response.status == 200:
                    messagebox.showinfo("✅ Успех", f"Ollama отвечает на {url}")
                else:
                    messagebox.showwarning("⚠️", f"Статус: {response.status}")
        except Exception as e:
            messagebox.showerror("❌ Ошибка", f"Не удалось подключиться:\n{e}")
    
    def apply_config(self):
        self.config.config.provider_type = self.provider_var.get()
        self.config.config.local_base_url = self.local_url_var.get()
        self.config.config.local_model = self.local_model_var.get()
        self.config.config.openrouter_key = self.api_key_var.get()
        self.config.config.openrouter_model = self.cloud_model_var.get()


class AudioFrame(ttk.Frame):
    """Настройки аудио"""
    
    def __init__(self, parent, config_manager, **kwargs):
        super().__init__(parent, **kwargs)
        self.config = config_manager
        
        ttk.Label(self, text="🎤 Настройки аудио", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=10)
        
        ttk.Label(self, text="Чувствительность микрофона:").pack(anchor="w", padx=5)
        self.energy_var = tk.IntVar(value=config_manager.config.energy_threshold)
        ttk.Scale(self, from_=100, to=1000, variable=self.energy_var, orient="horizontal").pack(fill="x", padx=5)
        ttk.Label(self, textvariable=self.energy_var).pack(anchor="w", padx=5)
        
        ttk.Label(self, text="ID устройства (пусто = авто):").pack(anchor="w", padx=5, pady=(10, 0))
        self.device_var = tk.StringVar(value=str(config_manager.config.audio_device_index) if config_manager.config.audio_device_index is not None else "")
        ttk.Entry(self, textvariable=self.device_var).pack(fill="x", padx=5)
        
        ttk.Label(self, text="Путь к Vosk модели:").pack(anchor="w", padx=5, pady=(10, 0))
        self.vosk_var = tk.StringVar(value=config_manager.config.vosk_model_path)
        ttk.Entry(self, textvariable=self.vosk_var).pack(fill="x", padx=5)
    
    def apply_config(self):
        self.config.config.energy_threshold = self.energy_var.get()
        device_str = self.device_var.get().strip()
        self.config.config.audio_device_index = int(device_str) if device_str else None
        self.config.config.vosk_model_path = self.vosk_var.get()