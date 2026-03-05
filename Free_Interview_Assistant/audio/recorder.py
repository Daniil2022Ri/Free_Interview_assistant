import threading
import queue
import time
from typing import Optional, Callable

try:
    import speech_recognition as sr
    SPEECH_AVAILABLE = True
except ImportError:
    SPEECH_AVAILABLE = False


class AudioRecorder:
    """Запись аудио с микрофона"""
    
    def __init__(self, device_index: Optional[int] = None, energy_threshold: int = 400):
        if not SPEECH_AVAILABLE:
            raise ImportError("Установи: pip install SpeechRecognition PyAudio")
        
        self.device_index = device_index
        self.energy_threshold = energy_threshold
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = energy_threshold
        self.recognizer.pause_threshold = 0.8
        self.recognizer.dynamic_energy_threshold = True
        
        self.microphone = sr.Microphone(device_index=device_index)
        self.is_recording = False
        self.audio_queue = queue.Queue()
        self.stop_event = threading.Event()
        self.record_thread: Optional[threading.Thread] = None
    
    def start(self, on_audio: Callable[[sr.AudioData], None]):
        """Начать запись в отдельном потоке"""
        if self.is_recording:
            return
        
        self.is_recording = True
        self.stop_event.clear()
        
        def record_loop():
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1.0)
                
                while not self.stop_event.is_set():
                    try:
                        audio = self.recognizer.listen(source, timeout=3, phrase_time_limit=15)
                        on_audio(audio)
                    except sr.WaitTimeoutError:
                        continue
                    except Exception as e:
                        print(f"Ошибка записи: {e}")
                        time.sleep(0.5)
        
        self.record_thread = threading.Thread(target=record_loop, daemon=True)
        self.record_thread.start()
    
    def stop(self):
        """Остановить запись"""
        self.stop_event.set()
        self.is_recording = False
        if self.record_thread:
            self.record_thread.join(timeout=2)