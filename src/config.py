import os
import re
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

# ============================================================
# 项目路径
# ============================================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
CHROMA_DIR = os.path.join(BASE_DIR, "chroma_db")
STATIC_DIR = os.path.join(BASE_DIR, "static")
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")

# ============================================================
# 课程定义 — 自动扫描 data/ 目录，每个子文件夹 = 一门课
# 只需在 data/ 下新建文件夹放入 PDF，系统自动识别！
# ============================================================
# 可选：给文件夹起一个更漂亮的显示名（不填则用文件夹名）
COURSE_DISPLAY_NAMES = {
    "robotics": "智能机器人技术",
    "database": "数据库原理",
    "Software Engineering":"软件工程",
}


def get_courses():
    """
    自动扫描 data/ 目录，所有包含文件的子文件夹自动成为课程。
    返回格式与旧版 COURSES 完全兼容。
    """
    courses = {}
    if not os.path.exists(DATA_DIR):
        return courses

    for folder in sorted(os.listdir(DATA_DIR)):
        folder_path = os.path.join(DATA_DIR, folder)
        if not os.path.isdir(folder_path):
            continue
        # 检查文件夹里是否有文件
        try:
            has_files = any(
                os.path.isfile(os.path.join(folder_path, f))
                for f in os.listdir(folder_path)
            )
        except Exception:
            continue
        if not has_files:
            continue

        # 清理文件夹名中的特殊字符（ChromaDB collection 只允许 a-zA-Z0-9._-）
        safe_name = re.sub(r'[^a-zA-Z0-9._-]', '_', folder).strip('_')
        courses[folder] = {
            "name": COURSE_DISPLAY_NAMES.get(folder, folder),
            "data_dir": folder_path,
            "collection": f"course_{safe_name}",
        }

    return courses


# 启动时自动构建课程列表（兼容所有 from config import COURSES 的引用）
COURSES = get_courses()

# ============================================================
# 文本分块配置
# ============================================================
CHUNK_SIZE = 1500          # 中文密度高，略小于英文默认值
CHUNK_OVERLAP = 250        # 更大重叠保留跨边界语义

# ============================================================
# 检索配置
# ============================================================
RETRIEVAL_CANDIDATE_K = 15   # 初检候选数（取多些以提高召回）
RETRIEVAL_FINAL_K = 5        # 最终返回给 LLM 的片段数

# ============================================================
# 嵌入模型 — BAAI/bge-small-zh-v1.5（中文优化）
# ============================================================
EMBEDDING_MODEL_PATH = os.path.join(BASE_DIR, "models", "bge-small-zh-v1.5")
EMBEDDING_QUERY_INSTRUCTION = "为这个句子生成表示以用于检索相关文章："

# 如果中文模型未下载，回退到旧模型
if not os.path.exists(EMBEDDING_MODEL_PATH):
    EMBEDDING_MODEL_PATH = os.path.join(BASE_DIR, "models", "paraphrase-MiniLM-L3-v2")
    EMBEDDING_QUERY_INSTRUCTION = ""

# ============================================================
# LLM 配置 — 智谱AI GLM-4-Flash
# ============================================================
OPENAI_API_KEY = os.getenv("ZHIPU_API_KEY", "4321422cb9ef40c483292d7e10af4dbd.B0hBid6eDQbAO3fD")
OPENAI_BASE_URL = "https://open.bigmodel.cn/api/paas/v4/"
OPENAI_MODEL = "glm-4-flash"

# ============================================================
# 服务配置
# ============================================================
SERVER_HOST = "127.0.0.1"
SERVER_PORT = 8000
