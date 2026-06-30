# EduRAG — 课程智能问答与自测助手

> **方向三：个性化学习与知识管理Agent**  
> 合肥工业大学 人工智能应用项目实训  
> 顾雯雯 | 2023217515 | 智能科23-1班

---

## 项目简介

EduRAG 是一个基于 **RAG（检索增强生成）** 技术的课程专属智能知识库系统。上传课件后，可以用自然语言提问课程内容，系统自动检索相关知识并生成准确回答，还能自动出题自测。

**核心功能：**
- 📚 多课程知识库管理（自动发现 `data/` 下的课程文件夹）
- 🔍 智能语义检索（中文优化 BGE 嵌入模型 + 章节定位）
- 💬 自然语言问答（基于课程内容，标注引用来源）
- 📝 自测题生成（选择/判断/简答，支持难度分级）
- 🌐 美观的 Web 交互界面
- 📂 支持 PDF / PPTX / DOCX / TXT / Markdown 课件

---

## 快速开始

### 1. 环境准备
```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境（Windows）
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 下载中文嵌入模型
```bash
python download_models.py
```
> 如果 HuggingFace 无法访问，脚本会自动使用 ModelScope 镜像下载。

### 3. 放入课件
在 `data/` 下新建一个以课程名命名的文件夹（如 `data/机器学习/`），将 PDF、PPTX 等课件放进去。  
**系统会自动识别该文件夹为一门新课程！**

### 4. 启动
```bash
python run.py
```
浏览器自动打开 `http://127.0.0.1:8000`，开始使用！

---

## 项目结构

```
EduRAG/
├── run.py                # 启动入口（双击即可运行）
├── start.bat             # Windows 批处理备用启动
├── requirements.txt      # Python 依赖清单
├── download_models.py    # 下载中文嵌入模型
├── generate_report.py    # 生成实验报告 Word 文档
├── src/                  # 核心源代码
│   ├── config.py         # 全局配置（课程自动发现）
│   ├── document_loader.py# 文档加载（PDF/PPTX/DOCX/TXT/MD）
│   ├── text_splitter.py  # 中文语义文本分块
│   ├── embedding.py      # BGE 中文嵌入模型
│   ├── vector_store.py   # ChromaDB 向量存储
│   ├── retriever.py      # 智能检索（章节过滤+重排序）
│   ├── generator.py      # 答案生成（调用 GLM-4-Flash）
│   ├── quiz_generator.py # 自测题生成
│   ├── server.py         # FastAPI Web 后端
│   └── models.py         # Pydantic 数据模型
├── static/               # Web 前端
│   ├── index.html        # 页面结构
│   ├── style.css         # 样式
│   └── app.js            # 交互逻辑
├── data/                 # 课件存放目录（每门课一个子文件夹）
└── models/               # 本地 AI 模型（需下载）
```

---

## 技术架构

```
用户提问 → 语义向量检索 → 章节过滤 → 重排序 → LLM 生成答案
                ↑
    ChromaDB ← BGE嵌入模型 ← 文本分块 ← 文档加载 ← PDF/PPTX
```

| 组件 | 技术选型 |
|------|----------|
| 嵌入模型 | BAAI/bge-small-zh-v1.5（512维） |
| 向量数据库 | ChromaDB（余弦相似度） |
| 大语言模型 | 智谱AI GLM-4-Flash |
| Web 框架 | FastAPI + 原生 HTML/CSS/JS |
| 文档解析 | PyPDFium2 + python-pptx + Unstructured |

---

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/courses` | 列出所有课程及知识库状态 |
| POST | `/api/chat` | 问答（body: course + query） |
| POST | `/api/quiz` | 生成自测题 |
| POST | `/api/upload/{course}` | 上传课件到指定课程 |
| POST | `/api/build/{course}` | 重建课程知识库 |
| GET | `/docs` | Swagger 交互式 API 文档 |

---

## 添加新课程

**无需改代码！** 只需：

1. 在 `data/` 下新建文件夹（如 `data/操作系统/`）
2. 把课件 PDF/PPTX 丢进去
3. 重启服务器

> 如果文件夹是英文想显示中文名，在 `src/config.py` 的 `COURSE_DISPLAY_NAMES` 里加一行映射。
