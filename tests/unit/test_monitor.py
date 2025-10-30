import pytest
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pathlib import Path
import time


class TestEventHandler(FileSystemEventHandler):
    def __init__(self):
        self.events = []

    def on_any_event(self, event):
        self.events.append({
            'type': event.event_type,
            'path': str(event.src_path),
            'timestamp': time.time()
        })


@pytest.fixture
def event_handler():
    return TestEventHandler()


@pytest.fixture
def test_dir(tmp_path):
    return tmp_path / "raw"


def test_file_operations(test_dir, event_handler):
    # 创建测试文件
    test_file = test_dir / "test.log"
    test_file.write_text("initial content")

    # 触发创建事件
    observer = Observer()
    observer.schedule(event_handler, path=test_dir, recursive=False)
    observer.start()

    try:
        # 验证创建事件
        assert any(e['type'] == 'created' for e in event_handler.events)

        # 修改文件
        test_file.write_text("updated content")
        time.sleep(1)
        assert any(e['type'] == 'modified' for e in event_handler.events)

        # 删除文件
        test_file.unlink()
        time.sleep(1)
        assert any(e['type'] == 'deleted' for e in event_handler.events)
    finally:
        observer.stop()
        observer.join()