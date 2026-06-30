import os
import re
from langchain_community.document_loaders import PyPDFium2Loader, TextLoader
from langchain_community.document_loaders import UnstructuredWordDocumentLoader
from langchain_community.document_loaders import UnstructuredMarkdownLoader
from langchain.schema import Document


# ── 自定义 PPTX 加载器（不用 UnstructuredPowerPointLoader，太慢还容易卡）──
class PPTXLoader:
    """用 python-pptx 直接提取 PPTX 中所有文字，每张幻灯片为一个 Document"""

    def __init__(self, file_path):
        self.file_path = file_path

    def load(self):
        from pptx import Presentation
        prs = Presentation(self.file_path)
        docs = []
        for i, slide in enumerate(prs.slides, 1):
            texts = []
            for shape in slide.shapes:
                if hasattr(shape, 'text') and shape.text.strip():
                    texts.append(shape.text.strip())
            if texts:
                full_text = '\n'.join(texts)
                docs.append(Document(
                    page_content=full_text,
                    metadata={"source": self.file_path, "page": i}
                ))
        return docs


LOADER_MAP = {
    ".pdf": PyPDFium2Loader,
    ".txt": TextLoader,
    ".docx": UnstructuredWordDocumentLoader,
    ".md": UnstructuredMarkdownLoader,
    ".pptx": PPTXLoader,
}


def _extract_chapter(filename):
    """从文件名提取章节号，如 '第3章 智能机器人...' → '第3章'"""
    m = re.search(r'(第[一二三四五六七八九十\d]+章)', filename)
    return m.group(1) if m else None


def load_documents(data_path=None, course_name=None):
    """
    加载指定目录中的所有文档，附带增强元数据。

    参数:
        data_path: 文档目录路径
        course_name: 课程标识（如 'robotics', 'database'），写入 metadata
    返回:
        List[Document] — 每页/段落为一个 Document，metadata 包含:
            source, course, chapter, filename, page
    """
    if data_path is None:
        from config import COURSES
        if course_name and course_name in COURSES:
            data_path = COURSES[course_name]["data_dir"]

    if data_path is None or not os.path.exists(data_path):
        os.makedirs(data_path, exist_ok=True)
        print(f"📁 数据目录不存在: {data_path}")
        return []

    all_documents = []
    error_files = []
    file_count = 0

    for filename in sorted(os.listdir(data_path)):
        file_path = os.path.join(data_path, filename)
        if not os.path.isfile(file_path):
            continue

        ext = os.path.splitext(filename)[1].lower()
        if ext not in LOADER_MAP:
            continue

        try:
            loader_class = LOADER_MAP[ext]
            loader = loader_class(file_path)
            docs = loader.load()
            file_count += 1

            # 提取章节信息
            chapter = _extract_chapter(filename)

            # 增强每页/每段的元数据
            for doc in docs:
                doc.metadata["course"] = course_name or "unknown"
                doc.metadata["filename"] = filename
                doc.metadata["file_path"] = file_path
                if chapter:
                    doc.metadata["chapter"] = chapter
                # PyPDFium2 已有 page 字段，保留它

            all_documents.extend(docs)
            print(f"   ✅ [{course_name}] {filename} ({len(docs)} 页/段)")

        except Exception as e:
            error_files.append(f"{filename}: {str(e)[:80]}")
            print(f"   ⚠️ 跳过 [{course_name}] {filename}: {str(e)[:60]}")

    print(f"\n📊 [{course_name}] 共加载 {file_count} 个文件, {len(all_documents)} 个文档段")
    if error_files:
        print(f"⚠️ {len(error_files)} 个文件被跳过")

    return all_documents


def load_single_file(file_path, course_name=None):
    """加载单个文件"""
    ext = os.path.splitext(file_path)[1].lower()
    if ext not in LOADER_MAP:
        raise ValueError(f"不支持的文件格式: {file_path}")
    loader = LOADER_MAP[ext](file_path)
    docs = loader.load()
    filename = os.path.basename(file_path)
    chapter = _extract_chapter(filename)
    for doc in docs:
        doc.metadata["course"] = course_name or "unknown"
        doc.metadata["filename"] = filename
        doc.metadata["file_path"] = file_path
        if chapter:
            doc.metadata["chapter"] = chapter
    return docs
