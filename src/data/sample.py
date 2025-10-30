import os
import time
import logging
import psutil
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from logging.handlers import RotatingFileHandler

# ----------------------------- 日志配置 -----------------------------
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

rotating_handler = RotatingFileHandler(
    'watchdog.log',
    maxBytes=5 * 1024 * 1024,
    backupCount=3,
    encoding='utf-8'
)
rotating_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
logger.addHandler(rotating_handler)


# ----------------------------- 事件处理器 -----------------------------
class FileSizeFilter(logging.Filter):
    def __init__(self, min_size=1024):
        super().__init__()
        self.min_size = min_size

    def filter(self, record):
        return getattr(record, 'size', 0) > self.min_size


rotating_handler.addFilter(FileSizeFilter())


class MyHandler(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory:
            size = os.path.getsize(event.src_path)
            logger.info(
                "文件创建：%s | 大小：%d bytes",
                event.src_path, size,
                extra={'size': size}  # 传递参数
            )

    def on_modified(self, event):
        if not event.is_directory:
            logger.debug("文件修改：%s", event.src_path)

    def on_deleted(self, event):
        if not event.is_directory:
            logger.warning("文件删除：%s", event.src_path)

    def on_moved(self, event):
        if not event.is_directory:
            logger.info("文件移动：%s -> %s", event.src_path, event.dest_path)


# ----------------------------- 主程序 -----------------------------
if __name__ == "__main__":
    # 动态生成正确路径（B:\log_analysis\data\raw）
    script_path = Path(__file__).resolve()
    log_dir = script_path.parent.parent / "data" / "raw"  # 修正层级

    if not log_dir.exists():
        logger.info("创建目录: %s", log_dir)
        log_dir.mkdir(parents=True, exist_ok=True)

    event_handler = MyHandler()
    observer = Observer()
    observer.schedule(event_handler, path=str(log_dir), recursive=True)

    try:
        observer.start()
        logger.info("监控服务已启动 | 目标目录：%s", log_dir)
        while True:
            cpu = psutil.cpu_percent(interval=1)
            mem = psutil.virtual_memory().percent
            logger.debug("系统资源 - CPU：%.1f%% | 内存：%.1f%%", cpu, mem)
            time.sleep(5)
    except KeyboardInterrupt:
        logger.info("接收到中断信号，正在停止服务...")
        observer.stop()
    observer.join()