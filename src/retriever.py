import re
import os
from vector_store import get_vector_store
from config import RETRIEVAL_CANDIDATE_K, RETRIEVAL_FINAL_K


class Retriever:
    """
    课程感知检索器 — 按 collection 检索 + 章节/主题过滤 + 重排序
    """

    def __init__(self, course_name=None):
        self.course_name = course_name
        self.vector_store = get_vector_store(course_name)
        self.candidate_k = RETRIEVAL_CANDIDATE_K
        self.final_k = RETRIEVAL_FINAL_K

    def _extract_query_hints(self, query):
        """
        从查询中提取章节号和主题线索。
        返回: (chapter_tag, topic_keyword)
        """
        # 匹配章节号（支持中文数字和阿拉伯数字）
        chapter_map = {
            '一': '1', '二': '2', '三': '3', '四': '4', '五': '5',
            '六': '6', '七': '7', '八': '8', '九': '9', '十': '10',
        }
        chapter = None
        m = re.search(r'第([一二三四五六七八九十\d]+)章', query)
        if m:
            num = m.group(1)
            if num in chapter_map:
                num = chapter_map[num]
            chapter = f"第{num}章"

        # 提取主题关键词（去除疑问词和标点后的剩余文本）
        topic = None
        noise = [
            '讲了什么', '主要讲什么', '内容是什么', '是什么', '什么内容',
            '主要内容', '介绍一下', '详细说明', '包括哪些', '有哪些',
            '包含哪些', '主要包含', '主要有哪些', '主要讲了什么',
            '讲什么', '说什么', '包括什么', '包含了哪些', '讲的什么',
            '请', '帮我', '告诉我', '解释', '说明',
        ]
        remaining = query
        if chapter:
            remaining = remaining.replace(m.group(0), '')
        for w in noise:
            remaining = remaining.replace(w, '')
        # 去除标点符号和空白
        remaining = re.sub(r'[，,。.！!？?、；;：:\"\'（）()《》]', '', remaining)
        remaining = re.sub(r'\s+', '', remaining)
        remaining = re.sub(r'[\[\]【】]', '', remaining)
        if remaining and len(remaining) >= 1:
            topic = remaining[:15]

        return chapter, topic

    def _filter_by_metadata(self, results, key, value):
        """按 metadata 字段过滤结果"""
        if not value:
            return results
        filtered = []
        for r in results:
            meta_val = r.get('metadata', {}).get(key, '')
            if value in str(meta_val):
                filtered.append(r)
        return filtered if filtered else results  # 过滤为空则保留原结果

    def _rerank_by_relevance(self, results, query):
        """
        简单重排序：综合向量相似度 + 关键词匹配加分
        """
        keywords = re.findall(r'[一-鿿\w]+', query)
        for r in results:
            content = r.get('content', '')
            base_score = r.get('score', 0)
            # 关键词命中加分
            kw_bonus = sum(0.02 for kw in keywords if kw in content)
            # 标题/章节命中加分
            chapter = r.get('metadata', {}).get('chapter', '')
            if chapter and chapter in query:
                kw_bonus += 0.1
            r['final_score'] = min(base_score + kw_bonus, 1.0)

        results.sort(key=lambda x: x.get('final_score', 0), reverse=True)
        return results

    def retrieve(self, query, top_k=None, filter_chapter=True):
        """
        执行检索：先取候选 → 元数据过滤 → 重排序 → 返回 top_k
        """
        k = top_k or self.final_k

        # Step 1: 宽检索取候选
        results = self.vector_store.search(query, top_k=self.candidate_k)
        if not results:
            return []

        # Step 2: 章节/主题过滤
        if filter_chapter:
            chapter, topic = self._extract_query_hints(query)

            if chapter:
                print(f"🔍 章节过滤: {chapter}")
                results = self._filter_by_metadata(results, 'chapter', chapter)

            if topic and len(results) > k:
                topic_filtered = self._filter_by_metadata(results, 'filename', topic)
                if topic_filtered and len(topic_filtered) >= 1:
                    results = topic_filtered
                    print(f"🔍 主题过滤: {topic}")

        # Step 3: 重排序
        results = self._rerank_by_relevance(results, query)

        # Step 4: 返回 top-k
        return results[:k]

    def get_context(self, query, top_k=None, filter_chapter=True):
        """获取检索上下文（带来源标注）"""
        results = self.retrieve(query, top_k, filter_chapter)
        if not results:
            return "", []

        context_parts = []
        sources = []
        for i, r in enumerate(results, 1):
            content = r.get('content', '')
            meta = r.get('metadata', {})
            filename = meta.get('filename', '未知文件')
            chapter = meta.get('chapter', '')
            page = meta.get('page', '')

            src_label = filename
            if chapter:
                src_label += f" {chapter}"
            if page:
                src_label += f" p.{page}"

            context_parts.append(f"【参考{i} 来源：{src_label}】\n{content}")
            sources.append(src_label)

        return "\n\n---\n\n".join(context_parts), list(set(sources))


def retrieve_context(query, course_name=None, top_k=None):
    """便捷函数"""
    retriever = Retriever(course_name=course_name)
    return retriever.get_context(query, top_k)
