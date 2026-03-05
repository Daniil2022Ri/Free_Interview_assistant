#!/usr/bin/env python3
"""
Ghost GPT Open — Voice Assistant for Coding Interviews
Локальный, бесплатный, open-source
"""

import sys


def check_dependencies():
    """Проверка необходимых библиотек"""
    required = {
        "tkinter": "GUI (входит в стандартную поставку Python)",
        "speech_recognition": "pip install SpeechRecognition",
        "pyautogui": "pip install pyautogui",
        "pyperclip": "pip install pyperclip",
        "pytesseract": "pip install pytesseract",
        "keyboard": "pip install keyboard",
        "requests": "pip install requests",
        "vosk": "pip install vosk (опционально, для оффлайн-распознавания)",
        "pyaudio": "pip install PyAudio (может потребоваться portaudio)"
    }
    
    missing = []
    for module, install_cmd in required.items():
        try:
            if module == "tkinter":
                import tkinter
            else:
                __import__(module)
        except ImportError:
            if module in ["vosk", "pyaudio"]:
                print(f"⚠️ {module} не найден: {install_cmd}")
            else:
                missing.append((module, install_cmd))
    
    if missing:
        print("❌ Отсутствуют обязательные зависимости:")
        for mod, cmd in missing:
            print(f"   {mod}: {cmd}")
        print("\nУстанови: pip install " + " ".join([m[0] for m in missing]))
        return False
    
    return True


def main():
    """Главная функция"""
    if not check_dependencies():
        sys.exit(1)
    
    # Исправленный импорт — абсолютный от корня проекта
    from gui.main_window import main as gui_main
    
    print("🚀 Запуск Ghost GPT Open...")
    print("   Локальный голосовой ассистент для разработчиков")
    print("   GitHub: (добавишь ссылку позже)")
    print("-" * 50)
    
    gui_main()


if __name__ == "__main__":
    main()