import os
import sys
import time
import logging
import psutil
import yaml
import chardet
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from logging.handlers import RotatingFileHandler


# ----------------------------- 动态加载YAML配置 -----------------------------
def load_yaml_safely(file_path):
    """安全加载YAML文件，自动检测编码并处理异常"""
    try:
        with open(file_path, "rb") as f:
            raw_data = f.read()
            encoding = chardet.detect(raw_data)["encoding"] or "utf-8"
        with open(file_path, "r", encoding=encoding, errors="replace") as f:
            return yaml.safe_load(f)
    except Exception as e:
        logging.error(f"加载配置文件失败：{str(e)}")
        raise


# ----------------------------- 日志配置 -----------------------------
class FileSizeFilter(logging.Filter):
    """按文件大小过滤日志（仅记录大于1KB的操作）"""

    def __init__(self, min_size=1024):
        super().__init__()
        self.min_size = min_size

    def filter(self, record):
        return getattr(record, 'size', 0) > self.min_size


def setup_logging():
    """动态配置日志系统（增强编码处理）"""
    project_root = Path(__file__).resolve().parent.parent.parent
    logs_dir = project_root / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)

    # 强制使用UTF-8编码（解决中文乱码）
    rotating_handler = RotatingFileHandler(
        filename=str(logs_dir / "watchdog.log"),
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding='utf-8'
    )
    rotating_handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    ))
    rotating_handler.addFilter(FileSizeFilter())  # 过滤器绑定到处理器

    # 控制台处理器同样需要UTF-8
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    ))
    console_handler.setStream(sys.stdout)  # 确保输出流编码正确

    logging.basicConfig(
        level=logging.INFO,
        handlers=[rotating_handler, console_handler],
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    return logging.getLogger(__name__)


logger = setup_logging()


# ----------------------------- 文件监控逻辑 -----------------------------
class LogFileHandler(FileSystemEventHandler):
    def on_created(self, event):
        """仅记录.log文件且大于1KB的创建事件"""
        if not event.is_directory and event.src_path.endswith(".log"):
            size = os.path.getsize(event.src_path)
            # 关键：必须传递size参数[6,8](@ref)
            logger.info("文件创建：%s | 大小：%d bytes",
                        event.src_path, size,
                        extra={'size': size})  # 必须通过extra传递

    def on_modified(self, event):
        if not event.is_directory and "error.log" in event.src_path:
            logger.debug("关键日志修改：%s", event.src_path)

    def on_deleted(self, event):
        if not event.is_directory:
            logger.warning("文件删除：%s", event.src_path)

    def on_moved(self, event):
        if not event.is_directory:
            logger.info("文件移动：%s -> %s", event.src_path, event.dest_path)


# ----------------------------- 主程序 -----------------------------
if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent.parent
    try:
        config = load_yaml_safely(project_root / "config" / "config.yaml")
    except Exception as e:
        logger.error("配置加载失败，程序终止")
        sys.exit(1)

    log_dir = project_root / "data" / "raw"
    if not log_dir.exists():
        logger.info("创建监控目录：%s", log_dir)
        log_dir.mkdir(parents=True, exist_ok=True)

    # 路径验证（调试用）
    logger.debug("当前监控路径：%s", log_dir.resolve())

    observer = Observer()
    observer.schedule(LogFileHandler(), path=str(log_dir), recursive=True)
    observer.start()

    try:
        logger.info("监控服务已启动 | 目标目录：%s", log_dir)
        while observer.is_alive():
            cpu = psutil.cpu_percent(interval=1)
            mem = psutil.virtual_memory().percent
            logger.debug("系统资源 - CPU：%.1f%% | 内存：%.1f%%", cpu, mem)
            time.sleep(10)
    except KeyboardInterrupt:
        logger.info("接收到中断信号，正在停止服务...")
    finally:
        observer.stop()
        observer.join()