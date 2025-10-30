import yaml
from pathlib import Path
import logging
import os
import time
import psutil
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from src.processors.kafka_producer import LogProducer

# 配置日志
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.FileHandler('watchdog.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class EnhancedFileSystemHandler(FileSystemEventHandler):
    def __init__(self, config):
        super().__init__()
        self.producer = LogProducer(config)
        self.config = config

    def on_created(self, event):
        if not event.is_directory:
            try:
                size = os.path.getsize(event.src_path)
                logger.info(f"文件创建：{event.src_path} | 大小：{size} bytes")
                self.producer.send_event({
                    "event_type": "created",
                    "path": str(event.src_path.resolve()),
                    "size": size
                })
            except Exception as e:
                logger.error(f"创建事件异常: {str(e)}")

    def on_modified(self, event):
        if not event.is_directory:
            logger.debug(f"文件修改：{event.src_path}")

    def on_deleted(self, event):
        if not event.is_directory:
            logger.warning(f"文件删除：{event.src_path}")

    def on_moved(self, event):
        if event.is_directory:
            logger.info(f"文件移动：{event.src_path} -> {event.dest_path}")


def main():
    # main.py 中替换原有配置加载代码
    script_path = Path(__file__).resolve()
    config_path = Path(r"B:\log_analysis\config\config.yaml")
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)


    # 初始化监控路径
    log_dir = script_path.parent.parent / 'data' / 'raw'
    log_dir.mkdir(parents=True, exist_ok=True)

    # 初始化邮件报警
    from src.utils.alert import EmailAlert
    email_alert = EmailAlert(
        smtp_server=config['alert']['smtp']['server'],
        sender=config['alert']['smtp']['sender'],
        password=config['alert']['smtp']['password']
    )

    # 启动文件监控
    event_handler = EnhancedFileSystemHandler(config)
    observer = Observer()
    observer.schedule(event_handler, path=log_dir, recursive=True)
    observer.start()

    try:
        while True:
            cpu = psutil.cpu_percent(interval=1)
            mem = psutil.virtual_memory().percent
            logger.debug(f"资源监控 - CPU:{cpu}% | MEM:{mem}%")

            if cpu > config['monitor']['cpu_threshold']:
                email_alert.send_alert(
                    "admin@example.com",
                    "CPU警报",
                    f"CPU使用率超过阈值：{cpu}%"
                )

            time.sleep(5)
    except KeyboardInterrupt:
        observer.stop()
        observer.join()


if __name__ == "__main__":
    main()