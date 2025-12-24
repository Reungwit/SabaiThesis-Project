#!/usr/bin/env python
import os
import sys
from pathlib import Path

def main():
    # แก้ไขจุดนี้: บังคับให้ Python มองเห็นพาธของโฟลเดอร์ชั้นนอกสุดเป็นอันดับแรก
    # เพื่อแก้ปัญหา ModuleNotFoundError: No module named 'webdoc.webdoc'
    current_path = Path(__file__).resolve().parent
    parent_path = current_path.parent
    sys.path.insert(0, str(parent_path)) # แทรกพาธของ Root เข้าไป

    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'webdoc.webdoc.settings')
    # On Local
    # os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'webdoc.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError("Couldn't import Django...") from exc
    execute_from_command_line(sys.argv)

if __name__ == '__main__':
    main()