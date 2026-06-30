"""
生成 EduRAG 实验报告 Word 文档
作者: 顾雯雯  学号: 2023217515  合肥工业大学 智能科23-1班
"""

import sys
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

import os
import datetime
from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# 项目根目录
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPORT_PATH = os.path.join(BASE_DIR, "EduRAG实验报告_顾雯雯_2023217515.docx")

doc = Document()

# ═══════════════════════════════════════════════════
# 页面设置
# ═══════════════════════════════════════════════════
for section in doc.sections:
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(3.18)
    section.right_margin = Cm(3.18)


# ═══════════════════════════════════════════════════
# 样式定义
# ═══════════════════════════════════════════════════
def set_font(run, name_cn='宋体', name_en='Times New Roman', size=Pt(12), bold=False, color=None):
    """统一字体设置：中文用宋体，英文用 Times New Roman"""
    run.font.size = size
    run.font.bold = bold
    run.font.name = name_en
    r = run._element
    rPr = r.get_or_add_rPr()
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:eastAsia'), name_cn)
    rFonts.set(qn('w:ascii'), name_en)
    rFonts.set(qn('w:hAnsi'), name_en)
    rPr.insert(0, rFonts)
    if color:
        run.font.color.rgb = color


def add_paragraph_with_style(text, font_size=Pt(12), bold=False, alignment=None,
                              space_before=0, space_after=6, first_line_indent=None,
                              font_name_cn='宋体'):
    """添加正文段落"""
    p = doc.add_paragraph()
    if alignment is not None:
        p.alignment = alignment
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    if first_line_indent:
        p.paragraph_format.first_line_indent = first_line_indent
    run = p.add_run(text)
    set_font(run, name_cn=font_name_cn, size=font_size, bold=bold)
    return p


def add_heading_1(text):
    """一级标题：黑体三号加粗"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after = Pt(12)
    run = p.add_run(text)
    set_font(run, name_cn='黑体', name_en='Arial', size=Pt(16), bold=True)
    return p


def add_heading_2(text):
    """二级标题：黑体四号加粗"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(8)
    run = p.add_run(text)
    set_font(run, name_cn='黑体', name_en='Arial', size=Pt(14), bold=True)
    return p


def add_heading_3(text):
    """三级标题：黑体小四加粗"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    set_font(run, name_cn='黑体', name_en='Arial', size=Pt(12), bold=True)
    return p


def add_body(text):
    """正文段落：宋体小四，首行缩进2字符"""
    return add_paragraph_with_style(
        text, font_size=Pt(12), first_line_indent=Cm(0.74),
        font_name_cn='宋体'
    )


def add_figure_placeholder(caption, width_inches=5.5):
    """插入图片占位符 + 图注"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)

    # 占位框（用表格模拟）
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cell = table.cell(0, 0)
    cell.width = Inches(width_inches)

    # 设置单元格边框
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    for edge in ('top', 'left', 'bottom', 'right'):
        element = OxmlElement(f'w:{edge}')
        element.set(qn('w:val'), 'dashed')
        element.set(qn('w:sz'), '6')
        element.set(qn('w:color'), '999999')
        tcBorders.append(element)
    tcPr.append(tcBorders)

    # 填充内容
    cell_p = cell.paragraphs[0]
    cell_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = cell_p.add_run(f'📷 请在此处插入截图：\n{caption}')
    set_font(run, size=Pt(10), color=RGBColor(0x99, 0x99, 0x99))

    # 图注
    cap_p = doc.add_paragraph()
    cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_p.paragraph_format.space_before = Pt(2)
    cap_p.paragraph_format.space_after = Pt(10)
    run = cap_p.add_run(caption)
    set_font(run, name_cn='宋体', size=Pt(10), bold=False)

    return table


def add_bullet(text):
    """添加项目符号段落"""
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.74)
    p.paragraph_format.first_line_indent = Cm(-0.37)
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run('• ' + text)
    set_font(run, name_cn='宋体', size=Pt(12))
    return p


# ═══════════════════════════════════════════════════
# 封面
# ═══════════════════════════════════════════════════
for _ in range(4):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('人工智能应用项目实训')
set_font(run, name_cn='黑体', name_en='Arial', size=Pt(26), bold=True)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(12)
run = p.add_run('实验报告')
set_font(run, name_cn='黑体', name_en='Arial', size=Pt(22), bold=True)

doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('方向三：个性化学习与知识管理Agent')
set_font(run, name_cn='宋体', size=Pt(16), bold=False)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('—— 课程专属智能问答与自测助手 (EduRAG)')
set_font(run, name_cn='宋体', size=Pt(14))

for _ in range(6):
    doc.add_paragraph()

info_lines = [
    '姓    名：顾雯雯',
    '学    号：2023217515',
    '学    校：合肥工业大学',
    '班    级：智能科23-1班',
    f'日    期：{datetime.date.today().strftime("%Y年%m月%d日")}',
]
for line in info_lines:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(line)
    set_font(run, name_cn='宋体', size=Pt(14))

doc.add_page_break()

# ═══════════════════════════════════════════════════
# 目录占位
# ═══════════════════════════════════════════════════
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('目  录')
set_font(run, name_cn='黑体', size=Pt(16), bold=True)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(6)
run = p.add_run('（请在 Word 中插入自动目录：引用 → 目录 → 自动目录）')
set_font(run, size=Pt(10), color=RGBColor(0x99, 0x99, 0x99))

doc.add_page_break()

# ═══════════════════════════════════════════════════
# 一、实验目的
# ═══════════════════════════════════════════════════
add_heading_1('一、实验目的')

add_body('随着人工智能技术的迅猛发展，大语言模型（LLM）在自然语言处理领域展现出强大的能力。'
         '然而，通用大模型在面对特定领域知识时存在"幻觉"问题——即编造不存在的事实。'
         '检索增强生成（Retrieval-Augmented Generation, RAG）技术通过将外部知识库与大语言模型相结合，'
         '有效解决了这一问题，成为当前AI应用开发的核心范式之一。')

add_body('本实验选择"方向三：个性化学习与知识管理Agent"，旨在完成以下目标：')

objectives = [
    '深入理解RAG（检索增强生成）技术的完整工作流程，包括文档加载、文本分块、向量嵌入、语义检索和答案生成五大核心环节；',
    '掌握向量数据库（ChromaDB）的使用方法，理解基于语义相似度的文档检索原理；',
    '学习使用中文优化嵌入模型（BAAI/bge-small-zh-v1.5）将文本转化为高维向量，实现精准的语义匹配；',
    '构建基于FastAPI的Web服务后端和HTML/CSS/JS前端界面，实现完整的全栈应用开发；',
    '实现课程专属的智能问答功能，支持多课程知识库管理、章节定位检索、自动出题等教学场景；',
    '培养工程化思维，完成从需求分析、技术选型、系统设计到编码实现、测试优化的完整项目流程。',
]
for obj in objectives:
    add_bullet(obj)

# ═══════════════════════════════════════════════════
# 二、实验要求
# ═══════════════════════════════════════════════════
add_heading_1('二、实验要求')

add_heading_2('2.1 功能要求')

add_body('本实验项目需实现以下核心功能：')

add_heading_3('（1）多格式文档智能加载')
add_body('系统需支持加载PDF、TXT、DOCX、Markdown等多种格式的课件文档，'
         '自动提取文档中的文本内容，并记录文件的元数据信息（包括文件名、章节号、页码等），'
         '为后续的精准检索提供基础。')

add_heading_3('（2）中文语义文本分块')
add_body('将长文档按照语义边界智能切分为适当大小的文本块，'
         '使用中文标点符号（句号、问号、感叹号等）作为优先分隔符，'
         '保持块与块之间的适当重叠以防止语义断裂，确保每个文本块的内容完整且独立可读。')

add_heading_3('（3）中文优化向量嵌入与存储')
add_body('使用专为中文优化的嵌入模型将文本块转化为高维语义向量，'
         '存入ChromaDB向量数据库。系统需支持多课程独立存储，'
         '每门课程拥有独立的向量集合（Collection），确保课程间知识隔离。')

add_heading_3('（4）智能检索与问答')
add_body('用户以自然语言提问，系统需完成：语义向量检索、章节号智能识别与过滤、'
         '主题关键词匹配、检索结果重排序，最后将最相关的文档片段作为上下文提供给大语言模型生成答案。'
         '答案需引用具体的来源文件和章节。')

add_heading_3('（5）自测题自动生成')
add_body('基于课程知识库内容，系统需能够自动生成选择题、判断题、简答题等多种题型的自测题，'
         '支持按主题和难度级别出题，帮助用户检验学习效果。')

add_heading_3('（6）Web可视化交互界面')
add_body('构建基于浏览器的人机交互界面，支持课程选择与切换、对话式问答、'
         '课件文件上传与自动索引、自测题生成与展示等功能，提供良好的用户体验。')

add_heading_2('2.2 技术要求')

tech_reqs = [
    '使用Python作为主要开发语言，基于LangChain框架构建RAG流水线；',
    '使用ChromaDB作为向量数据库，存储文档的语义嵌入向量；',
    '使用BAAI/bge-small-zh-v1.5中文嵌入模型进行文本向量化；',
    '使用智谱AI GLM-4-Flash作为生成式大语言模型；',
    '使用FastAPI框架构建RESTful API后端服务；',
    '使用纯HTML/CSS/JavaScript构建前端界面，无需额外构建工具；',
    '代码结构清晰、模块化设计，遵循软件工程规范；',
    '在Windows 11 + VS Code环境下完成开发与调试。',
]
for req in tech_reqs:
    add_bullet(req)

# ═══════════════════════════════════════════════════
# 三、实验环境
# ═══════════════════════════════════════════════════
add_heading_1('三、实验环境')

add_heading_2('3.1 硬件环境')
add_bullet('操作系统：Windows 11 Home China (Build 26200)')
add_bullet('处理器：Intel/AMD 64位处理器')
add_bullet('内存：16 GB RAM')
add_bullet('硬盘：512 GB SSD')

add_heading_2('3.2 软件环境')

add_heading_3('开发工具')
add_bullet('集成开发环境：Visual Studio Code')
add_bullet('终端工具：Git Bash (MinGW64)')
add_bullet('Python版本：Python 3.12')
add_bullet('虚拟环境：venv')
add_bullet('版本管理：Git')

add_heading_3('核心依赖库')
libs = [
    'langchain (0.3.x) —— RAG流水线框架，提供文档加载、文本分割、检索链等核心组件；',
    'langchain-community (0.3.x) —— 社区维护的文档加载器集合；',
    'chromadb (0.5.x) —— 轻量级向量数据库，支持持久化存储和余弦相似度搜索；',
    'sentence-transformers (3.x) —— 嵌入模型加载与推理框架；',
    'BAAI/bge-small-zh-v1.5 —— 中文优化嵌入模型（512维向量），在C-MTEB中文评测中表现优异；',
    'FastAPI (0.115.x) —— 高性能异步Web框架，自动生成OpenAPI文档；',
    'Uvicorn (0.30.x) —— ASGI服务器，支持热重载开发模式；',
    'openai (1.86.x) —— OpenAI兼容API客户端，用于调用智谱AI大模型；',
    'jieba (0.42.x) —— 中文分词工具，辅助文本预处理；',
    'pypdf (5.x) —— PDF文档解析与文本提取；',
    'python-docx (1.1.x) —— Word文档读写（用于生成实验报告）；',
    'transformers (4.x) —— HuggingFace模型加载与推理框架；',
]
for lib in libs:
    add_bullet(lib)

add_heading_2('3.3 大语言模型服务')
add_bullet('模型名称：GLM-4-Flash（智谱AI免费模型）')
add_bullet('API地址：https://open.bigmodel.cn/api/paas/v4/')
add_bullet('调用方式：OpenAI兼容接口')

doc.add_page_break()

# ═══════════════════════════════════════════════════
# 四、实验内容
# ═══════════════════════════════════════════════════
add_heading_1('四、实验内容')

add_body('本实验按照软件工程的标准流程，依次完成需求分析、技术选型、系统设计、'
         '模块开发、系统集成、测试优化的全过程。以下按照实施顺序详细阐述各部分内容。')

# ── 4.1 ──
add_heading_2('4.1 项目需求分析与技术选型')

add_body('本项目的核心目标是构建一个面向高校课程的智能问答与自测助手系统。'
         '用户（学生）将课程课件（PDF格式为主）上传到系统中，'
         '系统自动构建课程专属知识库，之后用户可以就课程内容进行自然语言提问，'
         '系统基于RAG技术检索相关课件内容并结合大语言模型生成准确、有据可查的回答。')

add_body('在技术选型方面，经过对比分析，确定以下技术栈：'
         '嵌入模型选用BAAI/bge-small-zh-v1.5，该模型专为中文语义检索优化，'
         '在C-MTEB中文基准测试中表现优异，且模型体积小（约95MB），适合本地部署；'
         '向量数据库选用ChromaDB，其轻量级、零配置、支持持久化的特点非常适合课程项目场景；'
         '大语言模型选用智谱AI的GLM-4-Flash，免费且支持OpenAI兼容接口；'
         'Web框架选用FastAPI，其异步特性和自动文档生成显著提升开发效率。')

add_figure_placeholder('图1 项目技术架构图')
add_body('说明：请在运行项目后截图完整的技术架构或系统界面。')

# ── 4.2 ──
add_heading_2('4.2 系统架构设计')

add_body('EduRAG系统采用经典的分层架构设计，自底向上分为数据层、处理层、检索层、'
         '生成层和展示层五个层次，各层职责清晰，层间通过定义良好的接口进行通信。')

add_heading_3('（1）数据层（Data Layer）')
add_body('负责存储原始课件文件和向量化知识库。原始课件按课程分类存放在data目录的对应子目录中'
         '（如data/robotics/存放机器人课程课件，data/database/存放数据库课程课件）；'
         '向量化知识库以ChromaDB Collection的形式持久化存储在chroma_db目录中，'
         '每门课程拥有独立的Collection，实现课程间数据的物理隔离。')

add_heading_3('（2）处理层（Processing Layer）')
add_body('包含document_loader.py（文档加载）、text_splitter.py（文本分块）和'
         'embedding.py（向量嵌入）三个核心模块。文档加载器支持PDF/TXT/DOCX/MD四种格式，'
         '能在加载过程中自动提取章节号等元数据；文本分块器使用中文标点作为优先分隔符，'
         '保证语义完整性；嵌入模块使用BGE中文模型实现文档和查询的非对称编码。')

add_heading_3('（3）检索层（Retrieval Layer）')
add_body('由vector_store.py（向量存储管理）和retriever.py（检索器）组成。'
         '向量存储封装了ChromaDB的CRUD操作，支持多课程Collection管理；'
         '检索器实现了"宽检索→元数据过滤→重排序→截断返回"的四阶段检索流水线，'
         '并在其中集成了章节号识别、主题关键词匹配等优化策略。')

add_heading_3('（4）生成层（Generation Layer）')
add_body('包含generator.py（问答生成器）和quiz_generator.py（题目生成器）。'
         '问答生成器将检索到的上下文片段与用户问题组合成结构化Prompt，'
         '调用GLM-4-Flash模型生成流畅、准确且标注来源的回答；'
         '题目生成器基于课程内容自动生成多题型、多难度的自测题目。')

add_heading_3('（5）展示层（Presentation Layer）')
add_body('由server.py（FastAPI后端）和static/目录下的前端文件组成。'
         '后端提供RESTful API接口，前端使用原生HTML/CSS/JavaScript实现响应式界面，'
         '支持课程切换、对话交互、文件上传和题目展示等功能。')

add_figure_placeholder('图2 系统分层架构示意图')

# ── 4.3 ──
add_heading_2('4.3 知识库构建与文档处理')

add_body('知识库的构建是RAG系统的基石，其质量直接影响后续检索和生成的效果。'
         '本系统的知识库构建流程如下：')

add_heading_3('步骤一：课程数据组织')
add_body('首先将原始课件PDF文件按课程分类存放。本实验准备了两个课程的知识库：'
         '"智能机器人技术"课程包含第3章（运动控制与规划，115页）、第4章（机器人传感，102页）'
         '和第5章（机器人导航定位，76页）三份PDF课件；'
         '"数据库原理"课程包含第2章（关系型数据库，167页）和第5章（数据库完整性，95页）两份PDF课件。'
         '文件按课程分目录存放，便于后续独立管理和检索。')

add_figure_placeholder('图3 课程数据文件目录结构')

add_heading_3('步骤二：文档加载与元数据提取')
add_body('系统使用PyPDFium2Loader逐页加载PDF文件，在加载过程中自动从文件名中提取章节号'
         '（如"第3章 智能机器人运动控制与规划.pdf" → 章节号"第3章"），'
         '并为每一页文档标注元数据：课程名称（course）、文件名（filename）、'
         '文件路径（file_path）、章节号（chapter）和页码（page）。'
         '这些元数据为后续的精准检索和来源引用提供了关键支持。')

add_figure_placeholder('图4 文档加载过程终端输出')

add_heading_3('步骤三：中文语义文本分块')
add_body('使用RecursiveCharacterTextSplitter进行递归文本分块，'
         '设置chunk_size=1500字符、chunk_overlap=250字符。'
         '分隔符优先级从高到低依次为：段落换行（\\n\\n）→ 单换行（\\n）→ '
         '中文句号（。）→ 感叹号（！）→ 问号（？）→ 分号（；）→ 逗号（，）→ 空格 → 字符级。'
         '这种设计确保文本块在中文语义边界处断开，最大限度保持内容的完整性和独立性。'
         '最终"智能机器人技术"课程生成293个文本块，"数据库原理"课程生成262个文本块。')

add_figure_placeholder('图5 文本分块结果统计')

add_heading_3('步骤四：向量嵌入与存储')
add_body('使用BAAI/bge-small-zh-v1.5模型将每个文本块编码为512维的稠密向量。'
         'BGE模型采用非对称编码策略：文档文本直接编码，查询文本则添加指令前缀'
         '"为这个句子生成表示以用于检索相关文章："后再编码，这一策略能显著提升检索相关性。'
         '生成的向量通过ChromaDB的add方法批量写入对应课程的Collection中，'
         '采用余弦相似度作为向量距离度量。')

add_figure_placeholder('图6 向量嵌入模型加载与知识库构建完成截图')

# ── 4.4 ──
add_heading_2('4.4 智能检索与问答实现')

add_body('检索与问答是RAG系统的核心功能，本系统设计了一套四阶段检索流水线来确保检索质量：')

add_heading_3('阶段一：宽检索（Broad Retrieval）')
add_body('将用户查询通过BGE模型（带指令前缀）编码为向量，'
         '在对应课程的ChromaDB Collection中执行余弦相似度搜索，'
         '返回top_k×3=15个候选文档块。宽检索的目的是保证高召回率，'
         '避免遗漏相关知识片段。')

add_heading_3('阶段二：元数据过滤（Metadata Filtering）')
add_body('系统使用正则表达式从用户查询中智能提取章节号'
         '（如问题"第三章讲了什么" → 提取"第3章"）和主题关键词。'
         '然后在候选结果中按章节号进行精准过滤，仅保留来自对应章节文档的文本块。'
         '若用户同时提及章节和具体主题，则进一步按主题关键词筛选。'
         '这一机制有效避免了跨章节、跨课程的知识混淆。')

add_figure_placeholder('图7 章节过滤检索过程终端输出')

add_heading_3('阶段三：重排序（Re-ranking）')
add_body('对过滤后的结果进行综合评分：基础分为向量相似度得分（0-1之间），'
         '额外加分包括关键词命中（每个关键词+0.02分）和章节命中的额外奖励（+0.1分）。'
         '最终按综合得分降序排列，确保最相关、最精确的片段排在前面。')

add_heading_3('阶段四：答案生成（Answer Generation）')
add_body('将排名前5的文本片段按格式组装为结构化上下文（包含来源文件、章节、页码等信息），'
         '与用户问题一起填入精心设计的Prompt模板，调用GLM-4-Flash模型生成最终答案。'
         'Prompt中明确要求模型"严格基于参考内容回答，不编造信息"，并标注信息来源，'
         '有效抑制了大模型的幻觉倾向。')

add_figure_placeholder('图8 智能问答结果截图（网页版）')

# ── 4.5 ──
add_heading_2('4.5 自测题生成功能')

add_body('自测题生成是学习助手的重要功能模块。用户可选择课程和主题（也可留空随机出题），'
         '指定题目数量（1-20道）、难度级别（简单/中等/困难）和题型组合（选择题/判断题/简答题）。')

add_body('系统首先从课程知识库中获取相关上下文（指定主题时精准检索，留空时随机抽取），'
         '然后构建教师角色的Prompt，要求大模型严格基于课程内容出题，'
         '选择题需提供4个选项及正确答案，判断题需附解析，简答题需给出参考答案要点。'
         '生成的题目覆盖基础概念理解和综合应用两个认知层次，具有较好的教学价值。')

add_figure_placeholder('图9 自测题生成结果截图（网页版）')

# ── 4.6 ──
add_heading_2('4.6 Web前端界面开发')

add_body('前端采用单页面应用（SPA）架构，使用原生HTML/CSS/JavaScript实现，无需任何构建工具。'
         '页面采用左右分栏布局：左侧为课程管理侧栏，包含课程列表、操作按钮（上传课件、'
         '重建知识库、生成自测题）和知识库状态显示；右侧为主对话区，包含课程标签、'
         '聊天消息流和输入框。')

add_heading_3('核心技术点')
add_bullet('响应式布局：使用CSS Grid和Flexbox实现，支持不同屏幕尺寸自适应；')
add_bullet('聊天渲染：用户消息和AI回答以气泡形式展示，AI回答支持简单的Markdown渲染（加粗、代码块、列表）；')
add_bullet('来源标注：每条AI回答自动附带来源标签，显示文件名、章节和页码信息；')
add_bullet('示例问题：根据当前选中课程动态推荐示例问题，方便用户快速体验；')
add_bullet('拖拽上传：支持PDF文件的拖拽上传和点击选择，上传后自动索引到对应课程；')
add_bullet('Modal对话框：上传和出题功能以弹出层形式呈现，保持主界面整洁；')
add_bullet('Toast通知：操作结果以浮动通知形式提示用户，4秒后自动消失。')

add_figure_placeholder('图10 Web前端整体界面截图')
add_figure_placeholder('图11 上传课件弹窗界面截图')
add_figure_placeholder('图12 生成自测题弹窗界面截图')

# ── 4.7 ──
add_heading_2('4.7 API接口设计与测试')

add_body('系统基于FastAPI构建了完整的RESTful API接口，以下为核心接口说明：')

# API 表格
table = doc.add_table(rows=8, cols=3, style='Table Grid')
table.alignment = WD_ALIGN_PARAGRAPH.CENTER
headers = ['接口路径', '方法', '功能说明']
for i, h in enumerate(headers):
    cell = table.cell(0, i)
    cell.text = ''
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(h)
    set_font(run, size=Pt(10), bold=True)

api_data = [
    ['/api/courses', 'GET', '获取所有课程的知识库状态'],
    ['/api/chat', 'POST', '提交问题并获取AI回答及来源'],
    ['/api/quiz', 'POST', '根据指定参数生成自测题'],
    ['/api/upload/{course}', 'POST', '上传PDF课件到指定课程'],
    ['/api/build/{course}', 'POST', '重建指定课程的知识库'],
    ['/', 'GET', '返回Web前端页面'],
    ['/docs', 'GET', 'FastAPI自动生成的Swagger文档'],
]
for row_idx, row_data in enumerate(api_data, 1):
    for col_idx, text in enumerate(row_data):
        cell = table.cell(row_idx, col_idx)
        cell.text = ''
        p = cell.paragraphs[0]
        if col_idx == 0:
            run = p.add_run(text)
            set_font(run, size=Pt(9), name_cn='Consolas')
        else:
            run = p.add_run(text)
            set_font(run, size=Pt(10))

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(4)
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('表1 EduRAG API接口列表')
set_font(run, size=Pt(10))

add_body('FastAPI框架自动为每个接口生成交互式文档（Swagger UI），'
         '开发者可直接在浏览器中访问http://127.0.0.1:8000/docs进行接口测试。')

add_figure_placeholder('图13 FastAPI Swagger自动文档界面截图')
add_figure_placeholder('图14 Postman或curl测试API接口截图')

doc.add_page_break()

# ═══════════════════════════════════════════════════
# 五、心得总结
# ═══════════════════════════════════════════════════
add_heading_1('五、心得总结')

add_body('通过本次"方向三：个性化学习与知识管理Agent"的实验项目，'
         '我完整体验了从零构建一个基于RAG技术的课程智能问答系统的全过程，'
         '在技术能力和工程思维两个层面都收获颇丰。以下从几个方面总结本次实验的心得体会。')

add_heading_2('5.1 对RAG技术的深入理解')

add_body('实验之前，我对RAG的认知停留在"检索+生成"的浅层概念上。'
         '通过亲手实现整个流水线，我深刻体会到RAG系统的性能瓶颈往往不在生成环节，'
         '而在检索环节——检索到的文档片段是否真正与问题相关，直接决定了最终答案的质量。'
         '这让我理解了为什么工业界在RAG系统上投入大量精力优化检索策略：'
         '混合检索（语义+关键词）、重排序（Re-ranking）、元数据过滤等方法'
         '虽增加了系统复杂度，但却是提升用户体验的关键。')

add_body('此外，嵌入模型的选择对中文场景的影响远超我的预期。'
         '初期使用英文优化的paraphrase-MiniLM-L3-v2模型时，'
         '中文检索效果明显不佳，经常出现答非所问的情况。'
         '替换为BAAI/bge-small-zh-v1.5中文模型后，检索精度有了质的提升，'
         '这让我认识到在AI应用开发中选择合适的模型底座的重要性。')

add_heading_2('5.2 软件工程实践的收获')

add_body('本项目虽然规模不大，但我严格按照软件工程流程推进：'
         '需求分析→技术选型→架构设计→模块开发→集成测试→文档撰写。'
         '这种结构化的开发方式让整个项目的推进有条不紊。'
         '特别是在模块化设计方面，将系统拆分为文档加载、文本分块、向量嵌入、'
         '向量存储、检索器、生成器、Quiz生成器、Web服务、前端界面等独立模块，'
         '每个模块职责单一、接口清晰，使得代码易于维护和扩展。')

add_body('在版本迭代方面，我经历了从CLI原型（v1.0）到Web应用（v2.0）的演化过程。'
         'v1.0阶段快速验证了RAG流水线的可行性，v2.0阶段则进行了全面的架构升级：'
         '替换中文嵌入模型、实现多课程管理、构建Web前后端。'
         '这种渐进式的开发策略降低了风险，每一步都有明确的目标和可验证的成果。')

add_heading_2('5.3 技术难点的攻克')

add_body('项目实施过程中遇到了几个典型的技术挑战：')

add_bullet('挑战一——中文嵌入模型下载困难：由于网络限制，HuggingFace模型仓库无法直接访问。'
           '最终通过ModelScope（中国镜像）成功下载BAAI/bge-small-zh-v1.5模型，'
           '体会到了在国内AI开发环境中寻找替代方案的实用技巧。')

add_bullet('挑战二——Windows GBK编码问题：Python在Windows系统上默认使用GBK编码输出，'
           '导致emoji和中文字符打印报错。通过在入口文件中调用'
           'sys.stdout.reconfigure(encoding=\'utf-8\')解决，加深了对跨平台编码问题的理解。')

add_bullet('挑战三——多课程知识隔离：随着知识库中课程增多，不同课程的知识容易在检索时混淆。'
           '解决方案是为每门课程创建独立的ChromaDB Collection，并在检索时明确指定课程范围，'
           '同时利用文档加载时注入的元数据进行二次过滤，有效解决了跨课程知识污染问题。')

add_bullet('挑战四——中文文本分块的语义完整性：简单按字符数切分中文文本容易在句中断开，破坏语义。'
           '通过精心设计分隔符优先级（段落→换行→句号→问号→感叹号→分号→逗号→空格→字符），'
           '配合250字符的重叠窗口，较有效地保持了文本块的语义完整性。')

add_heading_2('5.4 对未来学习的展望')

add_body('本次实验让我对AI应用开发有了真切的体感，也让我看到了进一步优化的方向：'
         '其一，可以引入混合检索策略（结合BM25关键词检索和向量语义检索），'
         '进一步提升检索召回率；其二，可以添加对话历史管理，支持多轮对话和上下文记忆；'
         '其三，可以引入交叉编码器（Cross-Encoder）对检索结果进行精细重排序；'
         '其四，可以探索Agent模式，让系统不仅被动回答，还能主动推荐学习内容和制定学习计划。')

add_body('总而言之，本次实验不仅让我掌握了RAG这一前沿AI技术的实践技能，'
         '更培养了我独立分析问题、设计方案、攻克难点的工程能力。'
         '这段经历将成为我未来在人工智能领域深入学习和研究的重要基石。')

# ═══════════════════════════════════════════════════
# 保存文档
# ═══════════════════════════════════════════════════
doc.save(REPORT_PATH)
print(f'✅ 实验报告已生成: {REPORT_PATH}')
print(f'📄 文件大小: {os.path.getsize(REPORT_PATH) / 1024:.1f} KB')
