/* ═══════════════════════════════════════════════════════════
   EduRAG 前端逻辑
   ═══════════════════════════════════════════════════════════ */

// ── 状态 ──
let activeCourse = '';
let courses = [];

// ── 初始化 ──
document.addEventListener('DOMContentLoaded', () => {
    loadCourses();
    setupInputListeners();
    setupDropzone();
});

// ── API 封装 ──
const API = {
    async get(url) {
        const res = await fetch(url);
        if (!res.ok) throw new Error(await res.text());
        return res.json();
    },
    async post(url, body) {
        const res = await fetch(url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body),
        });
        if (!res.ok) throw new Error(await res.text());
        return res.json();
    },
    async upload(url, formData) {
        const res = await fetch(url, { method: 'POST', body: formData });
        if (!res.ok) throw new Error(await res.text());
        return res.json();
    }
};

// ── 课程 ──
async function loadCourses() {
    try {
        const data = await API.get('/api/courses');
        courses = data.courses;
        renderCourseList();
        populateSelects();
        updateStatusDisplay();
    } catch (err) {
        showToast('加载课程失败: ' + err.message, 'error');
    }
}

function renderCourseList() {
    const container = document.getElementById('course-list');
    if (!courses.length) {
        container.innerHTML = '<div class="loading-text">暂无课程，请先添加</div>';
        return;
    }
    container.innerHTML = courses.map(c => `
        <div class="course-item ${c.key === activeCourse ? 'active' : ''}"
             onclick="selectCourse('${c.key}')">
            <div class="course-name">${c.name}</div>
            <div class="course-meta">
                <span class="status-dot ${c.status}"></span>
                ${c.file_count} 文件 · ${c.chunk_count} 块 · ${c.status === 'ready' ? '就绪' : '空'}
            </div>
        </div>
    `).join('');
}

function selectCourse(key) {
    activeCourse = key;
    const course = courses.find(c => c.key === key);
    document.getElementById('current-course-badge').textContent = course ? course.name : '选择课程';
    document.getElementById('current-course-status').textContent =
        course ? `${course.file_count} 文件 · ${course.chunk_count} 文本块` : '';

    renderCourseList();
    updateStatusDisplay();
    loadExampleQueries();

    // 如果知识库为空，提示重建
    if (course && course.status === 'empty') {
        showToast(`「${course.name}」知识库为空，请先上传课件或构建知识库`, 'info');
    }
}

function updateStatusDisplay() {
    if (!activeCourse) {
        document.getElementById('status-info').innerHTML =
            '<span class="status-dot"></span> 请选择课程';
        return;
    }
    const course = courses.find(c => c.key === activeCourse);
    if (!course) return;
    document.getElementById('status-info').innerHTML = `
        <span class="status-dot ${course.status}"></span>
        ${course.name}: ${course.chunk_count} 个文本块
    `;
}

function loadExampleQueries() {
    const container = document.getElementById('example-queries');
    const course = courses.find(c => c.key === activeCourse);
    if (!course) {
        container.innerHTML = '<p class="example-hint">💡 先选择一个课程</p>';
        return;
    }

    const examples = {
        robotics: [
            '第三章讲了什么？',
            '机器人导航定位的核心技术有哪些？',
            '机器人传感器分为哪几类？',
            '运动控制与规划的关系是什么？',
        ],
        database: [
            '关系型数据库的核心概念是什么？',
            '数据库完整性包括哪些类型？',
            '什么是参照完整性？',
            '第2章主要讲了什么？',
        ],
    };

    const queries = examples[activeCourse] || [
        '这门课主要讲什么？',
        '第一章的核心概念有哪些？',
        '请总结重要的知识点',
    ];

    container.innerHTML = `
        <p class="example-hint">💡 试试这些问题：</p>
        ${queries.map(q => `<span class="example-query" onclick="askExample('${q}')">${q}</span>`).join('')}
    `;
}

function populateSelects() {
    const uploadSelect = document.getElementById('upload-course-select');
    const quizSelect = document.getElementById('quiz-course-select');
    const options = courses.map(c => `<option value="${c.key}">${c.name}</option>`).join('');
    uploadSelect.innerHTML = '<option value="">请选择课程</option>' + options;
    quizSelect.innerHTML = '<option value="">请选择课程</option>' + options;
}

// ── 聊天 ──
function setupInputListeners() {
    const input = document.getElementById('query-input');
    input.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });
    // 自动调整高度
    input.addEventListener('input', () => {
        input.style.height = 'auto';
        input.style.height = Math.min(input.scrollHeight, 120) + 'px';
    });
}

async function sendMessage() {
    const input = document.getElementById('query-input');
    const query = input.value.trim();
    if (!query) return;

    if (!activeCourse) {
        showToast('请先在左侧选择一个课程', 'error');
        return;
    }

    // 渲染用户消息
    appendMessage('user', query);
    input.value = '';
    input.style.height = 'auto';

    // 渲染加载状态
    const loadingId = appendLoading();

    try {
        const data = await API.post('/api/chat', {
            course: activeCourse,
            query: query,
        });
        removeLoading(loadingId);
        appendMessage('assistant', data.answer, data.sources);
    } catch (err) {
        removeLoading(loadingId);
        appendMessage('assistant', '❌ 抱歉，请求失败: ' + err.message);
    }
}

function askExample(query) {
    document.getElementById('query-input').value = query;
    sendMessage();
}

function appendMessage(role, content, sources) {
    const container = document.getElementById('chat-messages');
    // 移除欢迎消息
    const welcome = container.querySelector('.welcome-message');
    if (welcome) welcome.remove();

    const div = document.createElement('div');
    div.className = `message ${role}`;

    const avatar = role === 'user' ? '🧑‍🎓' : '🤖';
    let bubbleContent = escapeHtml(content);

    // 简单的 Markdown 渲染
    bubbleContent = bubbleContent
        .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.+?)\*/g, '<em>$1</em>')
        .replace(/`([^`]+)`/g, '<code>$1</code>')
        .replace(/^### (.+)/gm, '<h3>$1</h3>')
        .replace(/^## (.+)/gm, '<h2>$1</h2>')
        .replace(/^# (.+)/gm, '<h1>$1</h1>')
        .replace(/^- (.+)/gm, '• $1')
        .replace(/\n/g, '<br>');

    // 添加来源标签
    if (sources && sources.length > 0) {
        bubbleContent += '<br><br>';
        sources.forEach(s => {
            const label = [s.filename, s.chapter, s.page ? 'p.' + s.page : '']
                .filter(Boolean).join(' · ');
            bubbleContent += `<span class="sources-tag">📄 ${escapeHtml(label)}</span> `;
        });
    }

    div.innerHTML = `
        <div class="avatar">${avatar}</div>
        <div class="bubble">${bubbleContent}</div>
    `;

    container.appendChild(div);
    scrollToBottom();
}

function appendLoading() {
    const container = document.getElementById('chat-messages');
    const welcome = container.querySelector('.welcome-message');
    if (welcome) welcome.remove();

    const id = 'loading-' + Date.now();
    const div = document.createElement('div');
    div.id = id;
    div.className = 'message assistant';
    div.innerHTML = `
        <div class="avatar">🤖</div>
        <div class="bubble"><span class="spinner"></span> 思考中...</div>
    `;
    container.appendChild(div);
    scrollToBottom();
    return id;
}

function removeLoading(id) {
    const el = document.getElementById(id);
    if (el) el.remove();
}

function scrollToBottom() {
    const container = document.getElementById('chat-messages');
    setTimeout(() => {
        container.scrollTop = container.scrollHeight;
    }, 50);
}

// ── 上传 ──
function showUploadDialog() {
    if (!activeCourse) {
        showToast('请先在左侧选择一个课程', 'error');
        return;
    }
    document.getElementById('upload-course-select').value = activeCourse;
    document.getElementById('upload-modal').classList.remove('hidden');
    document.getElementById('upload-progress').classList.add('hidden');
}

function closeModal(id) {
    document.getElementById(id).classList.add('hidden');
}

function setupDropzone() {
    const dropzone = document.getElementById('upload-dropzone');
    dropzone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropzone.classList.add('dragover');
    });
    dropzone.addEventListener('dragleave', () => {
        dropzone.classList.remove('dragover');
    });
    dropzone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropzone.classList.remove('dragover');
        const files = e.dataTransfer.files;
        if (files.length > 0) uploadFile(files[0]);
    });
}

function handleFileSelect(event) {
    const file = event.target.files[0];
    if (file) uploadFile(file);
}

async function uploadFile(file) {
    const courseSelect = document.getElementById('upload-course-select');
    const course = courseSelect.value;

    if (!course) {
        showToast('请先选择目标课程', 'error');
        return;
    }

    const progressDiv = document.getElementById('upload-progress');
    const progressText = progressDiv.querySelector('.progress-text');
    const progressFill = progressDiv.querySelector('.progress-fill');

    progressDiv.classList.remove('hidden');
    progressFill.style.width = '30%';
    progressText.textContent = `正在上传 ${file.name}...`;

    const formData = new FormData();
    formData.append('file', file);

    try {
        progressFill.style.width = '70%';
        progressText.textContent = '正在索引...';

        const data = await API.upload(`/api/upload/${course}`, formData);

        progressFill.style.width = '100%';
        progressText.textContent = data.message || '上传完成!';
        showToast(`✅ ${data.message}`, 'success');

        // 刷新课程列表
        setTimeout(async () => {
            await loadCourses();
            document.getElementById('upload-progress').classList.add('hidden');
            closeModal('upload-modal');
        }, 1000);
    } catch (err) {
        progressDiv.classList.add('hidden');
        showToast('上传失败: ' + err.message, 'error');
    }
}

// ── 重建知识库 ──
async function rebuildKB() {
    if (!activeCourse) {
        showToast('请先选择课程', 'error');
        return;
    }
    const course = courses.find(c => c.key === activeCourse);
    if (!confirm(`确定要重建「${course?.name || activeCourse}」的知识库吗？\n这将清空并重新索引所有课件。`)) {
        return;
    }

    showToast('正在重建知识库...', 'info');
    try {
        const data = await API.post(`/api/build/${activeCourse}`);
        showToast(`✅ 知识库已重建: ${data.file_count} 个文件, ${data.chunk_count} 个文本块`, 'success');
        await loadCourses();
        if (activeCourse) selectCourse(activeCourse);
    } catch (err) {
        showToast('重建失败: ' + err.message, 'error');
    }
}

// ── 出题 ──
function showQuizDialog() {
    if (!activeCourse) {
        showToast('请先选择课程', 'error');
        return;
    }
    document.getElementById('quiz-course-select').value = activeCourse;
    document.getElementById('quiz-modal').classList.remove('hidden');
    document.getElementById('quiz-result').classList.add('hidden');
}

async function generateQuiz() {
    const course = document.getElementById('quiz-course-select').value;
    const topic = document.getElementById('quiz-topic').value.trim();
    const numQuestions = parseInt(document.getElementById('quiz-num').value) || 5;
    const difficulty = document.getElementById('quiz-difficulty').value;

    const typeCheckboxes = document.querySelectorAll('#quiz-modal .checkbox-group input[type="checkbox"]:checked');
    const questionTypes = Array.from(typeCheckboxes).map(cb => cb.value);

    if (!course) {
        showToast('请选择课程', 'error');
        return;
    }
    if (!questionTypes.length) {
        showToast('请至少选择一种题型', 'error');
        return;
    }

    const resultDiv = document.getElementById('quiz-result');
    resultDiv.classList.remove('hidden');
    resultDiv.innerHTML = '<span class="spinner" style="border-color:rgba(0,0,0,0.3);border-top-color:#6c5ce7;"></span> 正在生成题目...';

    try {
        const data = await API.post('/api/quiz', {
            course: course,
            topic: topic || null,
            num_questions: numQuestions,
            question_types: questionTypes,
            difficulty: difficulty,
        });
        resultDiv.innerHTML = escapeHtml(data.quiz)
            .replace(/\n/g, '<br>')
            .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
    } catch (err) {
        resultDiv.innerHTML = '❌ 生成失败: ' + err.message;
    }
}

// ── 侧栏折叠 ──
function toggleSidebar() {
    document.getElementById('sidebar').classList.toggle('collapsed');
}

// ── 工具函数 ──
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function showToast(message, type) {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transition = 'opacity 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

// 点击 Modal 背景关闭
document.addEventListener('click', (e) => {
    if (e.target.classList.contains('modal-overlay')) {
        e.target.classList.add('hidden');
    }
});
