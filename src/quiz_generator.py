import openai
from config import OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL, COURSES
from retriever import Retriever


class QuizGenerator:
    """课程感知自测题生成器"""

    def __init__(self, api_key=None, base_url=None, model=None):
        self.api_key = api_key or OPENAI_API_KEY
        self.base_url = base_url or OPENAI_BASE_URL
        self.model = model or OPENAI_MODEL
        self.client = openai.OpenAI(api_key=self.api_key, base_url=self.base_url)

    def generate_quiz(self, course_name=None, topic=None, num_questions=5,
                      question_types=None, difficulty="中等"):
        """
        生成自测题目。

        参数:
            course_name: 课程标识
            topic: 指定主题 (None=随机抽取)
            num_questions: 题目数量
            question_types: 题型列表，默认 ['选择题', '判断题', '简答题']
            difficulty: 难度 '简单' / '中等' / '困难'
        """
        if question_types is None:
            question_types = ['选择题', '判断题', '简答题']

        course_display = COURSES.get(course_name, {}).get("name", "课程") if course_name else "课程"

        # 获取上下文
        if topic:
            retriever = Retriever(course_name=course_name)
            context, sources = retriever.get_context(topic, top_k=8)
        else:
            # 随机抽取内容
            from vector_store import get_vector_store
            store = get_vector_store(course_name)
            all_data = store.get_all(limit=30)
            if all_data and all_data.get('documents') and all_data['documents']:
                import random
                # 选一段作为种子主题
                idx = random.randint(0, len(all_data['documents']) - 1)
                seed = all_data['documents'][idx][:200]
                retriever = Retriever(course_name=course_name)
                context, sources = retriever.get_context(seed, top_k=8)
            else:
                return f"⚠️「{course_display}」知识库为空，请先上传课程资料。"

        if not context or not context.strip():
            return f"⚠️「{course_display}」中未找到足够的课程内容来生成题目。"

        types_str = '、'.join(question_types)
        prompt = f"""你是一位经验丰富的「{course_display}」课程教师。请基于以下课程内容，生成{num_questions}道自测题。

【课程内容】
{context}

【出题要求】
1. 所有题目必须严格基于上述课程内容，答案能在其中找到明确依据
2. 题型分配: {types_str}
3. 难度: {difficulty}
4. 选择题需提供 A/B/C/D 四个选项，并标注正确答案
5. 判断题需给出正确答案（正确/错误）及简要解析
6. 简答题需提供参考答案要点（分条列出）
7. 题目应覆盖基础概念理解和综合应用两个层次
8. 输出格式美观、便于阅读
9. 在开头注明: 📝 {course_display} 自测题 (难度: {difficulty})

【自测题】"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system",
                     "content": f"你是「{course_display}」课程的资深教师，擅长设计考察学生理解深度的自测题。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=2000,
                timeout=120,
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"❌ 生成题目时出错: {str(e)}"


def create_quiz(course_name=None, topic=None, num_questions=5,
                question_types=None, difficulty="中等"):
    """便捷函数"""
    generator = QuizGenerator()
    return generator.generate_quiz(
        course_name=course_name,
        topic=topic,
        num_questions=num_questions,
        question_types=question_types,
        difficulty=difficulty
    )
