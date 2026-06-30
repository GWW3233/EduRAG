import sys
import os
import torch
from transformers import AutoTokenizer, AutoModel
from config import EMBEDDING_MODEL_PATH, EMBEDDING_QUERY_INSTRUCTION

# Windows 下强制 UTF-8 输出
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass


class EmbeddingModel:
    """
    中文优化嵌入模型 — BAAI/bge-small-zh-v1.5
    BGE 模型是非对称的：查询需要加 instruction prefix，文档不需要
    """

    def __init__(self, model_path=None):
        if model_path is None:
            model_path = EMBEDDING_MODEL_PATH

        self.tokenizer = AutoTokenizer.from_pretrained(model_path, local_files_only=True)
        self.model = AutoModel.from_pretrained(model_path, local_files_only=True)
        self.model.eval()

        # 自动检测维度
        self.dimension = self.model.config.hidden_size
        self.model_name = os.path.basename(model_path)

        device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = self.model.to(device)
        self.device = device

        print(f"🧠 嵌入模型已加载: {self.model_name}")
        print(f"   维度: {self.dimension} | 设备: {device}")

    def _mean_pooling(self, outputs, attention_mask):
        """平均池化 — 对 padding token 做 mask"""
        embeddings = outputs.last_hidden_state
        mask = attention_mask.unsqueeze(-1).expand(embeddings.size()).float()
        summed = (embeddings * mask).sum(dim=1)
        counts = mask.sum(dim=1).clamp(min=1e-9)
        return summed / counts

    def _normalize(self, embeddings):
        """L2 归一化（余弦相似度用归一化向量点积等效）"""
        norms = embeddings.norm(dim=1, keepdim=True).clamp(min=1e-9)
        return embeddings / norms

    def encode(self, texts, normalize=True):
        """通用编码"""
        if isinstance(texts, str):
            texts = [texts]

        inputs = self.tokenizer(
            texts,
            padding=True,
            truncation=True,
            max_length=512,
            return_tensors="pt"
        ).to(self.device)

        with torch.no_grad():
            outputs = self.model(**inputs)
            embeddings = self._mean_pooling(outputs, inputs['attention_mask'])
            if normalize:
                embeddings = self._normalize(embeddings)

        return embeddings.cpu().numpy().tolist()

    def encode_documents(self, texts):
        """编码文档块 — 不加 instruction prefix"""
        return self.encode(texts)

    def encode_queries(self, queries):
        """编码查询 — 加 instruction prefix（BGE 模型的标准用法）"""
        if isinstance(queries, str):
            queries = [queries]
        instructed = [EMBEDDING_QUERY_INSTRUCTION + q for q in queries]
        return self.encode(instructed)

    def encode_query(self, query):
        """单个查询编码（兼容旧接口）"""
        return self.encode_queries([query])[0]


import os

# 全局单例
_embedding_model = None


def get_embedding_model():
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = EmbeddingModel()
    return _embedding_model
