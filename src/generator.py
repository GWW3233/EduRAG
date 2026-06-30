import os
import openai
from config import OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL, COURSES
from retriever import Retriever


class QAGenerator:
    """课程感知问答生成器"""

    def __init__(self, api_key=None, base_url=None, model=None):
        self.api_key = api_key or OPENAI_API_KEY
        self.base_url = base_url or OPENAI_BASE_URL
        self.model = model or OPENAI_MODEL
        self.client = openai.OpenAI(api_key=self.api_key, base_url=self.base_url)

    def generate_answer(self, query, course_name=None, context=None, top_k=None):
        """
        基于检索到的上下文生成答案。
        course_name 用于加载对应课程的 collection 和显示名称。
        """
        # 获取课程显示名称
        course_display = COURSES.get(course_name, {}).get("name", course_name or "课程") if course_name else "课程"

        # 检索上下文
        source_summary = ""
        if context is None:
            retriever = Retriever(course_name=course_name)
            results = retriever.retrieve(query, top_k=top_k, filter_chapter=True)

            if not results:
                return f"⚠️ 在「{course_display}」知识库中未找到相关信息，请先上传课程资料。"

            context_parts = []
            sources = []
            for i, res in enumerate(results, 1):
                meta = res.get('metadata', {})
                filename = meta.get('filename', '未知文件')
                chapter = meta.get('chapter', '')
                page = meta.get('page', '')
                content = res.get('content', '')

                src_label = filename
                if chapter:
                    src_label += f" · {chapter}"
                if page:
                    src_label += f" · p.{page}"

                context_parts.append(f"【参考片段 {i} | {src_label}】\n{content}")
                sources.append(filename)

            context = "\n\n---\n\n".join(context_parts)
            unique_sources = list(set(sources))
            source_summary = f"\n\n📚 以上信息来源于：{', '.join(unique_sources)}"
        else:
            source_summary = ""

        if not context or not context.strip():
            return f"⚠️ 在「{course_display}」知识库中未找到相关信息。"

        # 构建 prompt
        prompt = f"""你是一位「{course_display}」课程的专业学习助手。请严格基于以下参考内容回答用户问题。

【参考内容】
{context}

【用户问题】
{query}

【回答要求】
1. 严格基于参考内容回答，不要编造任何信息
2. 如果参考内容不足以回答，请明确说明"参考资料中未包含此信息"
3. 回答要清晰、有条理，适当使用分点、编号
4. 关键概念和专业术语要解释清楚
5. 参考内容来自哪份文件/章节，请在回答中自然提及
{source_summary}

【回答】"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system",
                     "content": f"你是「{course_display}」课程的严谨、专业的学习助手。严格只基于提供的参考材料回答问题。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1500,
                timeout=120,
            )
            answer = response.choices[0].message.content
            if source_summary:
                answer += source_summary
            return answer
        except Exception as e:
            return f"❌ 生成答案时出错: {str(e)}"

    def chat(self, query, course_name=None, top_k=None):
        return self.generate_answer(query, course_name=course_name, top_k=top_k)


def ask_question(query, course_name=None, top_k=None):
    generator = QAGenerator()
    return generator.chat(query, course_name=course_name, top_k=top_k)
