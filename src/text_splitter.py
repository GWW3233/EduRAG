from langchain.text_splitter import RecursiveCharacterTextSplitter
from config import CHUNK_SIZE, CHUNK_OVERLAP


def split_documents(documents, chunk_size=None, chunk_overlap=None):
    """
    中文语义感知的文档分块。
    使用中文标点作为优先分隔符，确保语义完整性。
    """
    if chunk_size is None:
        chunk_size = CHUNK_SIZE
    if chunk_overlap is None:
        chunk_overlap = CHUNK_OVERLAP

    # 分隔符按优先级排列：段落 → 句子 → 子句 → 词 → 字符
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=[
            "\n\n",     # 段落
            "\n",       # 换行
            "。",       # 中文句号
            "！",       # 感叹号
            "？",       # 问号
            "；",       # 分号
            "，",       # 逗号
            "、",       # 顿号
            ".",        # 英文句号
            "!",
            "?",
            ";",
            " ",        # 空格
            "",         # 字符级
        ],
        length_function=len,
        keep_separator=True,   # 保留分隔符，不丢失标点
    )

    chunks = text_splitter.split_documents(documents)
    print(f"✂️ {len(documents)} 个文档段 → {len(chunks)} 个文本块 "
          f"(size={chunk_size}, overlap={chunk_overlap})")

    return chunks
