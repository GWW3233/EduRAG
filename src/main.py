import os
import sys

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from document_loader import load_documents
from text_splitter import split_documents
from vector_store import get_vector_store
from embedding import get_embedding_model
from generator import ask_question
from quiz_generator import create_quiz
from config import DATA_DIR


def build_knowledge_base():
    """构建知识库：加载文档→分块→向量化→存储"""
    print("\n" + "=" * 50)
    print("📚 开始构建知识库...")
    print("=" * 50 + "\n")

    # 1. 加载文档
    documents = load_documents()
    if not documents:
        print("⚠️ 未找到任何文档，请将课件放入 data/ 目录")
        return False

    # 2. 分块
    chunks = split_documents(documents)
    if not chunks:
        print("⚠️ 文档切分失败")
        return False

    # 3. 获取嵌入模型
    embedding_model = get_embedding_model()

    # 4. 存入向量数据库
    vector_store = get_vector_store()

    # 清空旧数据（可选，默认保留旧数据，可取消注释下方代码清空）
    # vector_store.clear()

    vector_store.add_documents(chunks, embedding_model)

    print("\n✅ 知识库构建完成！")
    print(f"📊 共索引 {vector_store.count()} 个文本块")
    return True


def interactive_chat():
    """交互式问答"""
    print("\n" + "=" * 50)
    print("💬 EduRAG 智能问答模式")
    print("=" * 50)
    print("输入你的问题，按 Enter 发送")
    print("输入 'quit' 退出，输入 'quiz' 生成自测题")
    print("-" * 50 + "\n")

    while True:
        query = input("\n🧑‍🎓 你: ").strip()

        if query.lower() in ['quit', 'exit', 'q']:
            print("\n👋 再见！")
            break

        if query.lower() == 'quiz':
            print("\n📝 正在生成自测题...")
            quiz = create_quiz(num_questions=5)
            print("\n" + quiz)
            continue

        if not query:
            continue

        print("\n🤖 助手: ", end="")
        answer = ask_question(query)
        print(answer)


def main():
    """主函数"""
    print("\n" + "=" * 50)
    print("🎯 EduRAG：课程专属智能问答与自测助手")
    print("=" * 50)

    # 检查数据目录
    if not os.path.exists(DATA_DIR) or not os.listdir(DATA_DIR):
        print(f"\n⚠️ 数据目录 '{DATA_DIR}' 为空或不存在")
        print(f"请将你的课件（PDF/Word/TXT/Markdown）放入该目录")
        print(f"目录路径: {os.path.abspath(DATA_DIR)}")
        choice = input("\n是否现在创建目录并退出？(y/n): ")
        if choice.lower() == 'y':
            os.makedirs(DATA_DIR, exist_ok=True)
            print(f"✅ 已创建 {DATA_DIR}")
        return

    # 构建或更新知识库
    vector_store = get_vector_store()
    if vector_store.count() == 0:
        print("\n⚠️ 知识库为空，正在构建...")
        if not build_knowledge_base():
            return
    else:
        print(f"\n📊 知识库已就绪，包含 {vector_store.count()} 个文本块")
        choice = input("是否重新构建知识库？(y/n): ")
        if choice.lower() == 'y':
            vector_store.clear()
            build_knowledge_base()

    # 进入交互模式
    interactive_chat()


if __name__ == "__main__":
    main()