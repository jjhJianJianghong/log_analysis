# 功能：增强文件监控能力（补充watchdog功能）
from watchdog.events import FileSystemEventHandler

class EnhancedFileHandler(FileSystemEventHandler):
    def on_moved(self, event):
        """处理文件移动事件（原代码未覆盖）"""
        print(f"File moved: {event.src_path} -> {event.dest_path}")

