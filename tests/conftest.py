"""pytest 配置：把仓库根目录加入 sys.path，保证测试可直接导入项目模块。"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
