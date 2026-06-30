"""Pydantic 数据模型 — API 请求/响应"""

from pydantic import BaseModel, Field
from typing import List, Optional


# ── 课程 ──
class CourseInfo(BaseModel):
    key: str
    name: str
    chunk_count: int
    file_count: int
    status: str          # "ready" | "empty" | "building"


class CourseListResponse(BaseModel):
    courses: List[CourseInfo]


# ── 聊天 ──
class ChatRequest(BaseModel):
    course: str
    query: str


class SourceInfo(BaseModel):
    filename: str
    chapter: str = ""
    page: str = ""
    score: float = 0.0


class ChatResponse(BaseModel):
    answer: str
    sources: List[SourceInfo]
    course: str


# ── 出题 ──
class QuizRequest(BaseModel):
    course: str
    topic: Optional[str] = None
    num_questions: int = Field(default=5, ge=1, le=20)
    question_types: List[str] = ["选择题", "判断题", "简答题"]
    difficulty: str = "中等"


class QuizResponse(BaseModel):
    quiz: str
    course: str


# ── 上传 / 构建 ──
class BuildResponse(BaseModel):
    course: str
    file_count: int
    chunk_count: int
    status: str


class UploadResponse(BaseModel):
    filename: str
    course: str
    status: str
    message: str = ""


# ── 通用 ──
class StatusResponse(BaseModel):
    status: str
    message: str = ""
