import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

from core.config_manager import ConfigManager
from gui.config_panel import ConfigPanel


class MainWindow:
    """Главное окно приложения"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Free Interview Assistant — Конфигурация")
        self.root.geometry("700x600")
        self.root.minsize(600, 500)
        
        self.config = ConfigManager()
        
        self._create_ui()
    
    def _create_ui(self):
        # Заголовок
        header = ttk.Frame(self.root)
        header.pack(fill="x", padx=10, pady=10)
        
        ttk.Label(header, text="🎤 Free Interview Assistant", font=("Segoe UI", 16, "bold")).pack(side="left")
        ttk.Label(header, text="v0.1.0 | Open Source", foreground="gray").pack(side="left", padx=10)
        
        # Панель настроек
        self.config_panel = ConfigPanel(self.root, self.config)
        self.config_panel.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Кнопки
        buttons = ttk.Frame(self.root)
        buttons.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(buttons, text="💾 Сохранить", command=self._save_config).pack(side="left", padx=5)
        ttk.Button(buttons, text="▶️ Запустить", command=self._launch).pack(side="left", padx=5)
        ttk.Button(buttons, text="❌ Выход", command=self.root.quit).pack(side="right", padx=5)
        
        # Статус
        self.status_var = tk.StringVar(value="Готов")
        ttk.Label(self.root, textvariable=self.status_var, relief="sunken").pack(fill="x", side="bottom")
        
        # Лог
        self.log_frame = ttk.LabelFrame(self.root, text="Лог")
        self.log_frame.pack(fill="x", padx=10, pady=5, side="bottom")
        
        self.log_text = scrolledtext.ScrolledText(self.log_frame, height=6, state="disabled")
        self.log_text.pack(fill="x", padx=2, pady=2)
    
    def _save_config(self):
        if self.config_panel.save_all():
            self.status_var.set("✅ Сохранено")
            self._log("Конфигурация сохранена")
            prompt = self.config.get_prompt_content()
            self._log(f"Промпт: {len(prompt)} символов")
        else:
            self.status_var.set("❌ Ошибка")
    
    def _launch(self):
        if not self.config_panel.save_all():
            return
        
        self._log(f"Запуск с провайдером: {self.config.config.provider_type}")
        messagebox.showinfo("Запуск", "Ассистент запускается...\n(Следующий модуль)")
    
    def _log(self, message: str):
        self.log_text.configure(state="normal")
        self.log_text.insert("end", f"{message}\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")
    
    def run(self):
        self.root.mainloop()


def main():
/*************  ✨ Windsurf Command ⭐  *************/
    """
    Запуск приложения
    """
/*******  95407ae4-8ef7-493c-9ef7-5798bea8c311  *******/
    app = MainWindow()
    app.run()


if __name__ == "__main__":
    main()