# 测试脚本示例（test_monitor.py)
import os
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


class TestHandler(FileSystemEventHandler):
    def __init__(self):
        self.events = []

        def on_any_event(self, event):
            self.events.append({
                'type': event.event_type,
                'path': event.src_path,
                'timestamp': time.time()
            })


# 测试用例
def test_basic_operations():
    test_dir = Path(r"B:\l0g_analysis\data\raw")
    test_file = test_dir / "test_file.txt"

    # 创建测试文件
    test_file.write_text("tests content")
    time.sleep(1) # 等待事件触发

    # 验证创建事件
    assert any(e['type'] == 'created' and e['path'] == str(test_file) for e in handler.events)

    # 修改测试文件
    test_file.write_text("update content")
    time.sleep(1)

    # 验证修改事件
    assert any(e['type']== 'modified' and e['path'] == str(test_file) for e in handler.events)

    # 删除测试文件
    test_file.unlink()
    time.sleep(1)

    # 验证删除事件
    assert any(e['type'] == 'deleted' and e['path'] == str(test_file) for e in handler.events)


