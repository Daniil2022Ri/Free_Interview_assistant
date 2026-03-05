from .main_window import MainWindow, main
from .config_panel import ConfigPanel
from gui.file_loader import FileLoaderFrame
self.file_frame = FileLoaderFrame(self, config_manager)

__all__ = ["MainWindow", "main", "ConfigPanel", "FileLoaderFrame"]