import chromadb
from chromadb.config import Settings
from config import CHROMA_DIR, RETRIEVAL_FINAL_K, COURSES
from embedding import get_embedding_model


class VectorStore:
    """ChromaDB 封装 — 支持多课程 collection"""

    def __init__(self, collection_name="edurag_knowledge"):
        self.collection_name = collection_name
        self.client = chromadb.PersistentClient(
            path=CHROMA_DIR,
            settings=Settings(anonymized_telemetry=False)
        )
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    def add_documents(self, chunks, embedding_model=None):
        """将文本块添加到向量数据库"""
        if embedding_model is None:
            embedding_model = get_embedding_model()

        documents = []
        metadatas = []
        ids = []

        for i, chunk in enumerate(chunks):
            if hasattr(chunk, 'page_content'):
                content = chunk.page_content
                meta = dict(chunk.metadata) if chunk.metadata else {}
            else:
                content = str(chunk)
                meta = {"source": "text"}

            # 清洗空白
            if not content or not content.strip():
                continue

            documents.append(content)
            # 精简 metadata，ChromaDB 不支持嵌套对象
            clean_meta = {
                "source": str(meta.get("source", meta.get("filename", ""))),
                "course": str(meta.get("course", "")),
                "chapter": str(meta.get("chapter", "")),
                "page": str(meta.get("page", "")),
                "filename": str(meta.get("filename", "")),
            }
            metadatas.append(clean_meta)
            ids.append(f"chunk_{i}_{abs(hash(content)) % 10000000}")

        if not documents:
            print("⚠️ 没有有效文档块可添加")
            return 0

        # 批量编码文档
        batch_size = 32
        for start in range(0, len(documents), batch_size):
            end = min(start + batch_size, len(documents))
            batch_docs = documents[start:end]
            embeddings = embedding_model.encode_documents(batch_docs)
            self.collection.add(
                documents=batch_docs,
                embeddings=embeddings,
                metadatas=metadatas[start:end],
                ids=ids[start:end]
            )

        print(f"✅ 已添加 {len(documents)} 个文本块到 [{self.collection_name}]")
        return len(documents)

    def search(self, query, top_k=None, embedding_model=None):
        """语义检索"""
        if top_k is None:
            top_k = RETRIEVAL_FINAL_K
        if embedding_model is None:
            embedding_model = get_embedding_model()

        query_embedding = embedding_model.encode_query(query)

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"]
        )

        retrieved = []
        if results['documents'] and results['documents'][0]:
            for i, doc in enumerate(results['documents'][0]):
                retrieved.append({
                    'content': doc,
                    'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                    'score': 1 - results['distances'][0][i] if results['distances'] else 0
                })

        return retrieved

    def clear(self):
        """清空当前 collection"""
        self.client.delete_collection(self.collection_name)
        self.collection = self.client.create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        print(f"🗑️ [{self.collection_name}] 已清空")

    def count(self):
        return self.collection.count()

    def get_all(self, limit=100):
        """获取 collection 中的所有文档（用于检查和调试）"""
        return self.collection.get(limit=limit)


# ============================================================
# Collection 管理器 — 按课程名获取对应的 VectorStore
# ============================================================
_store_cache = {}


def get_vector_store(course_name=None):
    """
    获取指定课程的向量存储。
    如果不指定 course_name，使用默认 collection。
    """
    if course_name and course_name in COURSES:
        coll_name = COURSES[course_name]["collection"]
    elif course_name:
        coll_name = f"course_{course_name}"
    else:
        coll_name = "edurag_knowledge"

    if coll_name not in _store_cache:
        _store_cache[coll_name] = VectorStore(collection_name=coll_name)
    return _store_cache[coll_name]


def list_course_status():
    """返回所有已定义课程的知识库状态"""
    status = {}
    for course_key, course_info in COURSES.items():
        coll_name = course_info["collection"]
        try:
            client = chromadb.PersistentClient(
                path=CHROMA_DIR,
                settings=Settings(anonymized_telemetry=False)
            )
            collection = client.get_collection(coll_name)
            chunk_count = collection.count()
            # 统计文件数
            data = collection.get(limit=min(chunk_count, 1000)) if chunk_count > 0 else None
            file_count = 0
            if data and data.get('metadatas'):
                files = set(m.get('filename', '') for m in data['metadatas'] if m)
                file_count = len(files)
            status[course_key] = {
                "name": course_info["name"],
                "chunk_count": chunk_count,
                "file_count": file_count,
                "status": "ready" if chunk_count > 0 else "empty",
                "data_dir": course_info["data_dir"],
            }
        except Exception:
            status[course_key] = {
                "name": course_info["name"],
                "chunk_count": 0,
                "file_count": 0,
                "status": "empty",
                "data_dir": course_info["data_dir"],
            }
    return status
