"""
EduRAG 启动入口 — 双击即可运行
用法:
    python run.py              # 启动 Web 服务
    python run.py --cli         # 启动 CLI 交互模式
    python run.py --build all   # 构建所有课程的知识库
"""

import sys
import os
import subprocess

# ═══════════════════════════════════════════════════════
# 自动激活虚拟环境：如果当前不是 venv 的 Python，自动切换到 venv
# ═══════════════════════════════════════════════════════
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VENV_PYTHON = os.path.join(BASE_DIR, "venv", "Scripts", "python.exe")

if os.path.exists(VENV_PYTHON) and sys.executable.lower() != VENV_PYTHON.lower():
    # 当前不在 venv 中，用 venv 的 Python 重新启动自己（避免 GBK 编码问题，用 ASCII）
    subprocess.call([VENV_PYTHON] + sys.argv)
    if not sys.stdout.isatty():
        input("\nPress Enter to exit...")
    sys.exit(0)

# Windows 下强制 UTF-8 输出
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

# 确保项目根目录在 path 中
sys.path.insert(0, os.path.join(BASE_DIR, "src"))


def main():
    args = sys.argv[1:]

    if "--cli" in args:
        from main import main as cli_main
        cli_main()

    elif "--build" in args:
        from config import COURSES
        from document_loader import load_documents
        from text_splitter import split_documents
        from embedding import get_embedding_model
        from vector_store import get_vector_store

        target = "all"
        for a in args:
            if a.startswith("--build="):
                target = a.split("=")[1]

        courses_to_build = list(COURSES.keys()) if target == "all" else [target]

        emb = get_embedding_model()
        for course_name in courses_to_build:
            if course_name not in COURSES:
                print(f"⚠️ 未知课程: {course_name}")
                continue

            info = COURSES[course_name]
            print(f"\n📚 构建 [{course_name}] {info['name']}...")
            docs = load_documents(info["data_dir"], course_name=course_name)
            if not docs:
                print(f"   ⚠️ 无文档，跳过")
                continue

            chunks = split_documents(docs)
            store = get_vector_store(course_name)
            store.clear()
            store.add_documents(chunks, emb)
            print(f"   ✅ 完成: {store.count()} 个文本块")

        print("\n🎉 全部知识库构建完成!")

    else:
        import uvicorn
        from config import SERVER_HOST, SERVER_PORT

        print("""
╔══════════════════════════════════════════════╗
║        🎓 EduRAG v2.0 — 课程智能问答助手      ║
║   方向三：个性化学习与知识管理Agent            ║
╚══════════════════════════════════════════════╝
        """)
        print(f"🌐 访问地址: http://{SERVER_HOST}:{SERVER_PORT}")
        print(f"📖 API 文档: http://{SERVER_HOST}:{SERVER_PORT}/docs")
        print()

        # 自动打开浏览器
        try:
            import webbrowser
            webbrowser.open(f"http://{SERVER_HOST}:{SERVER_PORT}")
        except Exception:
            pass

        uvicorn.run(
            "src.server:app",
            host=SERVER_HOST,
            port=SERVER_PORT,
            reload=False,
            log_level="info"
        )


if __name__ == "__main__":
    main()
