import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os


class FileLoaderFrame(ttk.LabelFrame):
    """Фрейм для загрузки текстового файла с промптом"""
    
    def __init__(self, parent, config_manager, **kwargs):
        super().__init__(parent, text="Системный промпт (текстовый файл)", **kwargs)
        self.config = config_manager
        
        self._create_widgets()
        self._load_current_path()
    
    def _create_widgets(self):
        # Путь к файлу
        self.path_var = tk.StringVar()
        
        row = ttk.Frame(self)
        row.pack(fill="x", padx=5, pady=5)
        
        self.entry = ttk.Entry(row, textvariable=self.path_var, state="readonly")
        self.entry.pack(side="left", fill="x", expand=True)
        
        ttk.Button(row, text="Обзор...", command=self._browse_file).pack(side="left", padx=(5, 0))
        ttk.Button(row, text="✕ Очистить", command=self._clear_file).pack(side="left", padx=(5, 0))
        
        # Превью содержимого
        preview_frame = ttk.LabelFrame(self, text="Превью (первые 500 символов)")
        preview_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.preview_text = tk.Text(preview_frame, height=8, wrap="word", state="disabled")
        self.preview_text.pack(fill="both", expand=True, padx=2, pady=2)
        
        # Статус
        self.status_var = tk.StringVar(value="Файл не выбран (будет использован промпт по умолчанию)")
        ttk.Label(self, textvariable=self.status_var, foreground="gray").pack(anchor="w", padx=5, pady=(0, 5))
    
    def _load_current_path(self):
        """Загрузка текущего пути из конфига"""
        path = self.config.config.prompt_file_path
        if path and os.path.exists(path):
            self.path_var.set(path)
            self._update_preview(path)
            self.status_var.set(f"✅ Загружен: {os.path.basename(path)}")
    
    def _browse_file(self):
        """Диалог выбора файла"""
        filetypes = [
            ("Текстовые файлы", "*.txt"),
            ("Markdown", "*.md"),
            ("Все файлы", "*.*")
        ]
        
        path = filedialog.askopenfilename(
            title="Выберите файл с системным промптом",
            filetypes=filetypes,
            defaultextension=".txt"
        )
        
        if path:
            self.path_var.set(path)
            self.config.config.prompt_file_path = path
            self._update_preview(path)
            self.status_var.set(f"✅ Выбран: {os.path.basename(path)} ({os.path.getsize(path)} байт)")
    
    def _clear_file(self):
        """Очистка выбора"""
        self.path_var.set("")
        self.config.config.prompt_file_path = ""
        self.preview_text.configure(state="normal")
        self.preview_text.delete("1.0", "end")
        self.preview_text.configure(state="disabled")
        self.status_var.set("Файл не выбран (будет использован промпт по умолчанию)")
    
    def _update_preview(self, path: str):
        """Обновление превью"""
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read(500)  # Только начало
                if len(f.read(1)) > 0:  # Проверяем, есть ли ещё
                    content += "\n\n... (файл продолжается)"
        except Exception as e:
            content = f"❌ Ошибка чтения: {e}"
        
        self.preview_text.configure(state="normal")
        self.preview_text.delete("1.0", "end")
        self.preview_text.insert("1.0", content)
        self.preview_text.configure(state="disabled")
    
    def get_path(self) -> str:
        """Возвращает текущий путь"""
        return self.path_var.get()