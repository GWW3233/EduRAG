"""
EduRAG Web 服务 — FastAPI 后端
"""

import os
import sys
import shutil
from pathlib import Path

# Windows 下强制 UTF-8 输出
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

# 确保项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from config import COURSES, STATIC_DIR, UPLOAD_DIR, SERVER_HOST, SERVER_PORT
from document_loader import load_documents, load_single_file
from text_splitter import split_documents
from embedding import get_embedding_model
from vector_store import get_vector_store, list_course_status
from generator import QAGenerator
from quiz_generator import QuizGenerator

# ── FastAPI 应用 ──
app = FastAPI(
    title="EduRAG - 课程智能问答助手",
    description="方向三：个性化学习与知识管理Agent",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs(UPLOAD_DIR, exist_ok=True)

# ── 全局实例 ──
qa_gen = QAGenerator()
quiz_gen = QuizGenerator()
embed_model = None  # lazy init


def get_embed():
    global embed_model
    if embed_model is None:
        embed_model = get_embedding_model()
    return embed_model


# ═══════════════════════════════════════════════════════════
# API 端点
# ═══════════════════════════════════════════════════════════

@app.get("/api/courses")
async def api_list_courses():
    """列出所有课程及其知识库状态"""
    status = list_course_status()
    courses = []
    for key, info in status.items():
        courses.append({
            "key": key,
            "name": info["name"],
            "chunk_count": info["chunk_count"],
            "file_count": info["file_count"],
            "status": info["status"],
        })
    return {"courses": courses}


@app.post("/api/build/{course_name}")
async def api_build_knowledge_base(course_name: str):
    """构建/重建指定课程的知识库"""
    if course_name not in COURSES:
        raise HTTPException(404, f"未知课程: {course_name}")

    course_info = COURSES[course_name]
    data_dir = course_info["data_dir"]

    if not os.path.exists(data_dir) or not os.listdir(data_dir):
        return {"course": course_name, "file_count": 0, "chunk_count": 0, "status": "empty",
                "message": f"数据目录为空: {data_dir}"}

    # 加载文档
    documents = load_documents(data_dir, course_name=course_name)
    if not documents:
        return {"course": course_name, "file_count": 0, "chunk_count": 0, "status": "error",
                "message": "未加载到任何文档"}

    # 统计文件数
    files = set(d.metadata.get("filename", "") for d in documents)

    # 切分
    chunks = split_documents(documents)

    # 存储
    store = get_vector_store(course_name)
    store.clear()
    emb = get_embed()
    store.add_documents(chunks, emb)

    return {
        "course": course_name,
        "file_count": len(files),
        "chunk_count": store.count(),
        "status": "ready"
    }


@app.post("/api/upload/{course_name}")
async def api_upload_file(course_name: str, file: UploadFile = File(...)):
    """上传 PDF 到指定课程"""
    if course_name not in COURSES:
        raise HTTPException(404, f"未知课程: {course_name}")

    # 验证文件类型
    ext = Path(file.filename).suffix.lower()
    if ext not in ['.pdf', '.txt', '.docx', '.md', '.pptx']:
        raise HTTPException(400, f"不支持的文件格式: {ext}，仅支持 PDF/TXT/DOCX/MD/PPTX")

    # 保存到对应课程目录
    course_data_dir = COURSES[course_name]["data_dir"]
    os.makedirs(course_data_dir, exist_ok=True)
    file_path = os.path.join(course_data_dir, file.filename)

    try:
        contents = await file.read()
        with open(file_path, "wb") as f:
            f.write(contents)
    except Exception as e:
        raise HTTPException(500, f"文件保存失败: {str(e)}")

    # 加载并索引新文件
    try:
        docs = load_single_file(file_path, course_name=course_name)
        if docs:
            chunks = split_documents(docs)
            store = get_vector_store(course_name)
            emb = get_embed()
            store.add_documents(chunks, emb)
            return {
                "filename": file.filename,
                "course": course_name,
                "status": "indexed",
                "message": f"已索引 {len(chunks)} 个文本块"
            }
    except Exception as e:
        return {
            "filename": file.filename,
            "course": course_name,
            "status": "saved_only",
            "message": f"文件已保存但索引失败: {str(e)[:100]}"
        }

    return {
        "filename": file.filename,
        "course": course_name,
        "status": "saved",
        "message": "文件已保存"
    }


@app.post("/api/chat")
async def api_chat(req: dict):
    """问答接口"""
    course = req.get("course", "")
    query = req.get("query", "").strip()

    if not query:
        raise HTTPException(400, "问题不能为空")

    # 检索
    from retriever import Retriever
    retriever = Retriever(course_name=course if course else None)
    results = retriever.retrieve(query)

    sources = []
    for r in results:
        meta = r.get('metadata', {})
        sources.append({
            "filename": meta.get('filename', '未知'),
            "chapter": meta.get('chapter', ''),
            "page": meta.get('page', ''),
            "score": round(r.get('final_score', r.get('score', 0)), 3)
        })

    # 生成答案
    answer = qa_gen.generate_answer(query, course_name=course if course else None)

    return {"answer": answer, "sources": sources, "course": course}


@app.post("/api/quiz")
async def api_quiz(req: dict):
    """生成自测题"""
    import traceback
    course = req.get("course", "")
    topic = req.get("topic")
    num_questions = req.get("num_questions", 5)
    question_types = req.get("question_types", ["选择题", "判断题", "简答题"])
    difficulty = req.get("difficulty", "中等")

    try:
        quiz = quiz_gen.generate_quiz(
            course_name=course if course else None,
            topic=topic,
            num_questions=num_questions,
            question_types=question_types,
            difficulty=difficulty
        )
        return {"quiz": quiz, "course": course}
    except Exception as e:
        tb = traceback.format_exc()
        print(f"Quiz error: {tb}")
        raise HTTPException(500, f"生成题目失败: {str(e)}")


# ═══════════════════════════════════════════════════════════
# 静态文件 & 前端
# ═══════════════════════════════════════════════════════════

@app.get("/")
async def serve_frontend():
    """返回前端页面"""
    index_path = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return JSONResponse({"message": "前端页面未找到，请创建 static/index.html"}, status_code=404)


# 挂载静态资源（CSS / JS）
if os.path.exists(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


# ═══════════════════════════════════════════════════════════
# 启动入口
# ═══════════════════════════════════════════════════════════

if __name__ == "__main__":
    import uvicorn
    print(f"\n🚀 EduRAG 服务启动中...")
    print(f"   地址: http://{SERVER_HOST}:{SERVER_PORT}")
    print(f"   文档: http://{SERVER_HOST}:{SERVER_PORT}/docs")
    uvicorn.run(app, host=SERVER_HOST, port=SERVER_PORT)
