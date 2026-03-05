import tkinter as tk
from tkinter import ttk, messagebox

# Исправленный импорт — абсолютный внутри пакета
from gui.file_loader import FileLoaderFrame


class ConfigPanel(ttk.Notebook):
    """Панель настроек с вкладками"""
    
    def __init__(self, parent, config_manager, **kwargs):
        super().__init__(parent, **kwargs)
        self.config = config_manager
        
        # Вкладка 1: Выбор провайдера
        self.provider_frame = ProviderFrame(self, config_manager)
        self.add(self.provider_frame, text="🤖 LLM Провайдер")
        
        # Вкладка 2: Файл промпта
        self.file_frame = FileLoaderFrame(self, config_manager)
        self.add(self.file_frame, text="📄 Промпт")
        
        # Вкладка 3: Аудио
        self.audio_frame = AudioFrame(self, config_manager)
        self.add(self.audio_frame, text="🎤 Аудио")
    
    def save_all(self):
        """Сохранение всех настроек"""
        # Собираем данные со всех вкладок
        self.provider_frame.apply_config()
        self.audio_frame.apply_config()
        
        # Валидация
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
        self._toggle_fields()  # Устанавливаем начальное состояние
    
    def _create_widgets(self):
        # Радиокнопки выбора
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
        
        # Фрейм для локальной модели
        self.local_frame = ttk.LabelFrame(self, text="Настройки локальной модели")
        self.local_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(self.local_frame, text="Base URL:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.local_url_var = tk.StringVar(value=self.config.config.local_base_url)
        ttk.Entry(self.local_frame, textvariable=self.local_url_var).grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        ttk.Label(self.local_frame, text="(Ollama: http://localhost:11434, LM Studio: http://localhost:1234)").grid(row=0, column=2, sticky="w")
        
        ttk.Label(self.local_frame, text="Модель:").grid(row=1, column=0, sticky="w", padx=5, pady=2)
        self.local_model_var = tk.StringVar(value=self.config.config.local_model)
        ttk.Entry(self.local_frame, textvariable=self.local_model_var).grid(row=1, column=1, sticky="ew", padx=5, pady=2)
        ttk.Label(self.local_frame, text="(пример: qwen2.5-coder:14b, llama3.1, phi4)").grid(row=1, column=2, sticky="w")
        
        self.local_frame.columnconfigure(1, weight=1)
        
        # Кнопка проверки Ollama
        ttk.Button(self.local_frame, text="🔍 Проверить подключение", command=self._test_local).grid(row=2, column=0, columnspan=3, pady=10)
        
        # Фрейм для OpenRouter
        self.cloud_frame = ttk.LabelFrame(self, text="Настройки OpenRouter")
        self.cloud_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(self.cloud_frame, text="API Key:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.api_key_var = tk.StringVar(value=self.config.config.openrouter_key)
        self.api_entry = ttk.Entry(self.cloud_frame, textvariable=self.api_key_var, show="•", width=50)
        self.api_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        
        self.show_key_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(self.cloud_frame, text="Показать", variable=self.show_key_var, command=self._toggle_key_visibility).grid(row=0, column=2)
        
        ttk.Label(self.cloud_frame, text="Модель:").grid(row=1, column=0, sticky="w", padx=5, pady=2)
        self.cloud_model_var = tk.StringVar(value=self.config.config.openrouter_model)
        ttk.Combobox(self.cloud_frame, textvariable=self.cloud_model_var, values=[
            "arcee-ai/trinity-mini:free",
            "meta-llama/llama-3.1-8b-instruct:free",
            "google/gemma-2-9b-it:free",
            "nousresearch/hermes-3-llama-3.1-405b:free"
        ]).grid(row=1, column=1, sticky="ew", padx=5, pady=2)
        
        ttk.Label(self.cloud_frame, text="Получить ключ: openrouter.ai/keys").grid(row=2, column=1, sticky="w", padx=5, pady=(0, 5))
        
        self.cloud_frame.columnconfigure(1, weight=1)
        
        # Информация
        info = ttk.LabelFrame(self, text="ℹ️ Информация")
        info.pack(fill="x", padx=5, pady=10)
        ttk.Label(info, text="Локальная модель = бесплатно, работает offline, требует установки Ollama\n"
                 "OpenRouter = облако, требует ключ, есть бесплатные модели с лимитами", 
                 justify="left").pack(padx=5, pady=5)
    
    def _toggle_fields(self):
        """Включение/выключение полей в зависимости от выбора"""
        is_local = self.provider_var.get() == "local"
        
        for child in self.local_frame.winfo_children():
            child.configure(state="normal" if is_local else "disabled")
        
        for child in self.cloud_frame.winfo_children():
            child.configure(state="disabled" if is_local else "normal")
    
    def _toggle_key_visibility(self):
        """Показать/скрыть API ключ"""
        self.api_entry.configure(show="" if self.show_key_var.get() else "•")
    
    def _test_local(self):
        """Тест подключения к Ollama"""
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
            messagebox.showerror("❌ Ошибка", f"Не удалось подключиться:\n{e}\n\nУбедись, что Ollama запущена (ollama serve)")
    
    def apply_config(self):
        """Применение настроек к конфигу"""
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
        
        # Порог энергии
        ttk.Label(self, text="Чувствительность микрофона (energy threshold):").pack(anchor="w", padx=5)
        self.energy_var = tk.IntVar(value=config_manager.config.energy_threshold)
        scale = ttk.Scale(self, from_=100, to=1000, variable=self.energy_var, orient="horizontal")
        scale.pack(fill="x", padx=5, pady=5)
        ttk.Label(self, textvariable=self.energy_var).pack(anchor="w", padx=5)
        
        # Устройство (опционально)
        ttk.Label(self, text="ID устройства (None = авто):").pack(anchor="w", padx=5, pady=(10, 0))
        self.device_var = tk.StringVar(value=str(config_manager.config.audio_device_index) if config_manager.config.audio_device_index is not None else "")
        ttk.Entry(self, textvariable=self.device_var).pack(fill="x", padx=5)
        ttk.Button(self, text="🔍 Список устройств", command=self._list_devices).pack(anchor="w", padx=5, pady=5)
        
        # Vosk путь
        ttk.Label(self, text="Путь к Vosk модели:").pack(anchor="w", padx=5, pady=(10, 0))
        self.vosk_var = tk.StringVar(value=config_manager.config.vosk_model_path)
        ttk.Entry(self, textvariable=self.vosk_var).pack(fill="x", padx=5)
    
    def _list_devices(self):
        """Показать список аудиоустройств"""
        try:
            import speech_recognition as sr
            m = sr.Microphone()
            devices = sr.Microphone.list_microphone_names()
            msg = "\n".join([f"[{i}] {name}" for i, name in enumerate(devices)])
            messagebox.showinfo("Устройства", msg[:1000])  # Обрезаем если очень много
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
    
    def apply_config(self):
        """Применение настроек"""
        self.config.config.energy_threshold = self.energy_var.get()
        device_str = self.device_var.get().strip()
        self.config.config.audio_device_index = int(device_str) if device_str else None
        self.config.config.vosk_model_path = self.vosk_var.get()