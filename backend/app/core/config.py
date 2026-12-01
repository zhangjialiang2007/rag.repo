"""后端全局配置与本地数据路径。"""

from pathlib import Path

# backend/ 目录
BASE_DIR = Path(__file__).resolve().parents[2]
# 本地数据根目录
DATA_DIR = BASE_DIR / ".data"
CHROMA_DIR = DATA_DIR / "chroma"
UPLOAD_DIR = DATA_DIR / "uploads"

for directory in (DATA_DIR, CHROMA_DIR, UPLOAD_DIR):
    directory.mkdir(parents=True, exist_ok=True)
