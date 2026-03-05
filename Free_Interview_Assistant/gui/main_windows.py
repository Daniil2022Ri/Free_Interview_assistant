import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading

from .config_panel import ConfigPanel
from ..core.config_manager import ConfigManager


class MainWindow:
    """Главное окно приложения"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Ghost GPT Open — Конфигурация")
        self.root.geometry("700x600")
        self.root.minsize(600, 500)
        
        # Менеджер конфигурации
        self.config = ConfigManager()
        
        self._create_ui()
    
    def _create_ui(self):
        # Заголовок
        header = ttk.Frame(self.root)
        header.pack(fill="x", padx=10, pady=10)
        
        ttk.Label(header, text="👻 Ghost GPT Open", font=("Segoe UI", 16, "bold")).pack(side="left")
        ttk.Label(header, text="v0.1.0 | Open Source", foreground="gray").pack(side="left", padx=10)
        
        # Панель настроек
        self.config_panel = ConfigPanel(self.root, self.config)
        self.config_panel.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Кнопки действий
        buttons = ttk.Frame(self.root)
        buttons.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(buttons, text="💾 Сохранить настройки", command=self._save_config).pack(side="left", padx=5)
        ttk.Button(buttons, text="▶️ Запустить ассистента", command=self._launch_assistant).pack(side="left", padx=5)
        ttk.Button(buttons, text="❌ Выход", command=self.root.quit).pack(side="right", padx=5)
        
        # Статусная строка
        self.status_var = tk.StringVar(value="Готов")
        ttk.Label(self.root, textvariable=self.status_var, relief="sunken").pack(fill="x", side="bottom")
        
        # Лог
        self.log_frame = ttk.LabelFrame(self.root, text="Лог")
        self.log_frame.pack(fill="x", padx=10, pady=5, side="bottom")
        
        self.log_text = scrolledtext.ScrolledText(self.log_frame, height=6, state="disabled")
        self.log_text.pack(fill="x", padx=2, pady=2)
    
    def _save_config(self):
        """Сохранение конфигурации"""
        if self.config_panel.save_all():
            self.status_var.set("✅ Настройки сохранены")
            self._log("Конфигурация сохранена")
            
            # Показываем промпт
            prompt = self.config.get_prompt_content()
            self._log(f"Загружен промпт ({len(prompt)} символов)")
        else:
            self.status_var.set("❌ Ошибка сохранения")
    
    def _launch_assistant(self):
        """Запуск основного цикла ассистента"""
        if not self.config_panel.save_all():
            return
        
        self._log("Запуск ассистента...")
        self._log(f"Провайдер: {self.config.config.provider_type}")
        
        # Здесь будет вызов основного модуля (в следующей итерации)
        messagebox.showinfo("Запуск", "Ассистент запускается...\n\n(В следующем модуле добавим интеграцию)")
    
    def _log(self, message: str):
        """Добавление в лог"""
        self.log_text.configure(state="normal")
        self.log_text.insert("end", f"{message}\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")
    
    def run(self):
        """Запуск главного цикла"""
        self.root.mainloop()


def main():
    """Точка входа для GUI"""
    app = MainWindow()
    app.run()


if __name__ == "__main__":
    main()