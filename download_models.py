"""
下载中文嵌入模型 BAAI/bge-small-zh-v1.5
优先使用 ModelScope（国内可访问），失败则回退 HuggingFace
"""
import os
import sys
import shutil

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TARGET_DIR = os.path.join(BASE_DIR, "models", "bge-small-zh-v1.5")

if os.path.exists(TARGET_DIR):
    print(f"模型已存在: {TARGET_DIR}")
    sys.exit(0)

print("正在下载 BAAI/bge-small-zh-v1.5 中文嵌入模型...")

# 方式一：ModelScope（国内更快）
try:
    from modelscope import snapshot_download
    print("使用 ModelScope 下载...")
    model_dir = snapshot_download("BAAI/bge-small-zh-v1.5", cache_dir=os.path.join(BASE_DIR, "models"))
    if model_dir != TARGET_DIR:
        if os.path.exists(TARGET_DIR):
            shutil.rmtree(TARGET_DIR)
        shutil.copytree(model_dir, TARGET_DIR)
    print(f"✅ 下载完成: {TARGET_DIR}")
    sys.exit(0)
except Exception as e:
    print(f"ModelScope 失败: {e}")

# 方式二：HuggingFace
try:
    from sentence_transformers import SentenceTransformer
    print("使用 HuggingFace 下载...")
    m = SentenceTransformer("BAAI/bge-small-zh-v1.5")
    m.save(TARGET_DIR)
    print(f"✅ 下载完成: {TARGET_DIR}")
    sys.exit(0)
except Exception as e:
    print(f"HuggingFace 也失败: {e}")
    print("\n请手动下载模型放到 models/bge-small-zh-v1.5/")
    sys.exit(1)
