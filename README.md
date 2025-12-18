# 多场景智能对话机器人系统 - 答辩报告

## 📋 目录

1. [项目概述](#项目概述)
2. [项目设计思路](#项目设计思路)
3. [技术架构](#技术架构)
4. [团队分工](#团队分工)
5. [核心功能实现](#核心功能实现)
6. [接口调用说明](#接口调用说明)
7. [核心函数代码详解](#核心函数代码详解)
8. [系统运行流程](#系统运行流程)
9. [技术栈与依赖](#技术栈与依赖)
10. [安装与部署](#安装与部署)
11. [项目亮点](#项目亮点)
12. [未来扩展](#未来扩展)

---

## 📖 项目概述

本项目是一个基于自然语言处理技术的**多场景智能对话机器人系统**，支持三种对话模式（闲聊对话、知识问答、客服咨询），具备对话历史管理、上下文理解、知识库管理、情感分析可视化等核心功能。系统采用Flask后端 + WebSocket实时通信 + 前端JavaScript的架构，集成DeepSeek大语言模型API，实现了智能对话路由和上下文感知的对话体验。

### 核心特性

- ✅ **多模式对话**：支持闲聊、问答、客服三种场景
- ✅ **智能路由**：知识库优先，大模型兜底
- ✅ **上下文理解**：支持多轮对话，保持对话连贯性
- ✅ **情感分析**：实时分析用户情感，可视化展示
- ✅ **知识库管理**：FAQ增删改查，批量导入
- ✅ **实时通信**：WebSocket双向实时通信
- ✅ **历史管理**：对话历史持久化存储，支持多会话管理

---

## 🎯 项目设计思路

### 2.1 整体架构设计

系统采用**前后端分离**的架构设计，通过WebSocket实现实时双向通信：

```
┌─────────────────────────────────────────────────────────┐
│                     前端层 (D)                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │  用户界面    │  │ WebSocket    │  │  数据可视化  │ │
│  │  (HTML/CSS)  │  │  客户端      │  │  (Canvas)    │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────┘
                        ↕ WebSocket
┌─────────────────────────────────────────────────────────┐
│                   应用层 (A)                            │
│  ┌──────────────────────────────────────────────────┐  │
│  │         Flask应用 (app.py)                      │  │
│  │  - 路由注册  - 模块整合  - 配置管理             │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                   业务逻辑层                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │ 对话管理 (B) │  │ NLP处理 (C)  │  │ 知识库 (C)   │ │
│  │              │  │              │  │              │ │
│  │ - 历史管理   │  │ - 模式路由   │  │ - FAQ检索    │ │
│  │ - 上下文管理 │  │ - 情感分析   │  │ - 相似度计算 │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │ LLM客户端(B) │  │ Prompt管理(C)│  │ WebSocket(B) │ │
│  │              │  │              │  │              │ │
│  │ - API调用    │  │ - Prompt设计 │  │ - 实时通信   │ │
│  │ - 错误处理   │  │ - 模式控制   │  │ - 事件处理   │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────┘
                        ↕ HTTP API
┌─────────────────────────────────────────────────────────┐
│                   外部服务层                            │
│  ┌──────────────────────────────────────────────────┐  │
│  │         DeepSeek API (大语言模型)                │  │
│  │  https://api.deepseek.com/v1/chat/completions   │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

### 2.2 设计原则

1. **模块化设计**：每个模块职责单一，便于维护和扩展
2. **智能路由策略**：知识库优先，大模型兜底，降低API调用成本
3. **上下文感知**：维护对话历史，支持多轮对话
4. **实时响应**：WebSocket双向通信，提供流畅的用户体验
5. **可扩展性**：预留接口，便于集成其他大模型或功能

### 2.3 对话流程设计

```
用户输入消息
    ↓
WebSocket接收 (websocket_handler.py)
    ↓
获取对话模式和上下文 (dialogue_manager.py)
    ↓
NLP处理 (nlp_processor.py)
    ├─ 情感分析 (sentiment_analyzer.py)
    └─ 根据模式路由
        ├─ 闲聊模式 → 直接调用大模型
        ├─ 问答模式 → 知识库搜索 → 无结果则调用大模型
        └─ 客服模式 → 关键词匹配 → 知识库搜索 → 无结果则调用大模型
    ↓
生成回复
    ├─ 知识库答案 (knowledge_base.py)
    └─ 大模型回复 (llm_client.py + prompt_manager.py)
    ↓
保存对话历史 (dialogue_manager.py)
    ↓
WebSocket返回结果 (websocket_handler.py)
    ↓
前端显示 (app.js)
```

---

## 🏗️ 技术架构

### 3.1 后端架构

- **框架**：Flask 3.0.0
- **实时通信**：Flask-SocketIO 5.3.6 (threading模式)
- **跨域支持**：Flask-CORS 4.0.0
- **配置管理**：python-dotenv 1.0.0

### 3.2 前端架构

- **基础技术**：HTML5 + CSS3 + JavaScript (ES6+)
- **实时通信**：Socket.IO客户端
- **数据可视化**：Canvas API
- **UI设计**：响应式布局，现代化界面

### 3.3 NLP技术栈

- **中文分词**：Jieba 0.42.1
- **情感分析**：SnowNLP 0.12.3
- **相似度计算**：Jaccard相似度算法
- **大语言模型**：DeepSeek API

---

## 👥 团队分工

### A - 项目负责人（架构设计、模块整合）

**负责模块**：
- `app.py` - 主应用入口
- `config.py` - 配置管理

**主要职责**：
1. 整体架构设计和技术选型
2. Flask应用初始化和模块整合
3. 配置管理和环境变量处理
4. 项目文档编写和代码审查

**核心代码文件**：
- `app.py`：应用创建、路由注册、WebSocket初始化
- `config.py`：配置类定义、环境变量读取

### B - 后端开发（对话逻辑、上下文管理）

**负责模块**：
- `routes.py` - REST API路由
- `websocket_handler.py` - WebSocket事件处理
- `dialogue_manager.py` - 对话历史管理
- `llm_client.py` - 大模型API调用

**主要职责**：
1. REST API接口设计和实现
2. WebSocket实时通信处理
3. 对话历史和上下文管理
4. DeepSeek API调用封装和错误处理
5. 智能路由控制（决定何时调用大模型）

**核心代码文件**：
- `routes.py`：健康检查、历史管理、知识库API
- `websocket_handler.py`：消息处理、模式切换、历史查询
- `dialogue_manager.py`：会话管理、历史存储、上下文提取
- `llm_client.py`：API调用、错误处理、可用性检查

### C - NLP工程（知识库、情感分析、Prompt设计）

**负责模块**：
- `knowledge_base.py` - 知识库管理
- `nlp_processor.py` - NLP处理核心
- `sentiment_analyzer.py` - 情感分析
- `prompt_manager.py` - Prompt管理

**主要职责**：
1. 知识库检索算法实现（Jaccard相似度）
2. 情感分析功能开发
3. 不同模式的Prompt设计和优化
4. 对话模式处理和路由逻辑
5. 中文分词和文本处理

**核心代码文件**：
- `knowledge_base.py`：FAQ管理、相似度搜索、Jieba分词
- `nlp_processor.py`：消息处理、模式路由、回复生成
- `sentiment_analyzer.py`：情感分析、关键词增强
- `prompt_manager.py`：Prompt模板、消息构建

### D - 前端开发（界面、WebSocket客户端）

**负责模块**：
- `frontend/templates/index.html` - 主页面
- `frontend/static/css/style.css` - 样式文件
- `frontend/static/js/app.js` - 前端逻辑

**主要职责**：
1. 用户界面设计和实现
2. WebSocket客户端开发
3. 情感分析可视化（Canvas图表）
4. 知识库管理界面
5. 历史会话管理界面
6. 响应式布局和交互优化

**核心代码文件**：
- `index.html`：页面结构、模态框、表单
- `style.css`：样式定义、响应式布局
- `app.js`：WebSocket通信、UI交互、数据可视化

---

## ⚙️ 核心功能实现

### 5.1 多模式对话系统

#### 5.1.1 闲聊对话模式 (Chat Mode)

**实现位置**：`backend/nlp_processor.py` → `_process_chat()`

**工作流程**：
1. 直接调用DeepSeek大模型
2. 使用闲聊模式的Prompt模板
3. 温度参数设置为0.8（更灵活、更有创造性）
4. 传入对话上下文，保持对话连贯性

**核心代码逻辑**：
```python
def _process_chat(self, message, context=None):
    if self.llm_client.is_available():
        messages = PromptManager.build_messages(
            mode='chat',
            user_message=message,
            context=context
        )
        llm_response = self.llm_client.chat(messages, temperature=0.8)
        return llm_response
    return self._get_fallback_response(message)
```

#### 5.1.2 知识问答模式 (QA Mode)

**实现位置**：`backend/nlp_processor.py` → `_process_qa()`

**工作流程**：
1. **优先搜索知识库**：使用Jaccard相似度算法匹配FAQ
2. **知识库有答案**：直接返回知识库答案
3. **知识库无答案**：调用大模型，并将知识库相关信息作为上下文
4. **大模型不可用**：返回默认提示

**核心代码逻辑**：
```python
def _process_qa(self, message, context=None):
    # 1. 知识库搜索
    kb_results = self.knowledge_base.search(message, top_k=3)
    
    # 2. 有答案则返回
    if kb_results and len(kb_results) > 0:
        return kb_results[0]['answer']
    
    # 3. 无答案则调用大模型
    if self.llm_client.is_available():
        kb_info = PromptManager.format_knowledge_base_info(kb_results)
        messages = PromptManager.build_messages(
            mode='qa',
            user_message=message,
            context=context,
            knowledge_base_info=kb_info
        )
        llm_response = self.llm_client.chat(messages, temperature=0.7)
        return llm_response
```

#### 5.1.3 客服咨询模式 (Service Mode)

**实现位置**：`backend/nlp_processor.py` → `_process_service()`

**工作流程**：
1. **关键词快速匹配**：常见客服问题（退款、退货、物流等）
2. **知识库搜索**：使用相似度算法匹配FAQ
3. **知识库有答案**：返回知识库答案
4. **知识库无答案**：调用大模型，温度参数0.5（更专业、更准确）
5. **大模型不可用**：返回默认客服回复

**核心代码逻辑**：
```python
def _process_service(self, message, context=None):
    # 1. 关键词匹配
    service_keywords = {
        '退款': '关于退款，请在订单页面申请...',
        '退货': '如需退货，请确保商品未使用...',
        # ...
    }
    for keyword, answer in service_keywords.items():
        if keyword in message_lower:
            return answer
    
    # 2. 知识库搜索
    kb_results = self.knowledge_base.search(message, top_k=3)
    if kb_results:
        return kb_results[0]['answer']
    
    # 3. 调用大模型（温度0.5，更专业）
    llm_response = self.llm_client.chat(messages, temperature=0.5)
```

### 5.2 智能路由策略

**实现位置**：`backend/nlp_processor.py` → `process_message()`

**路由逻辑**：
- **闲聊模式**：直接调用大模型（不查知识库）
- **问答模式**：知识库优先 → 大模型兜底
- **客服模式**：关键词匹配 → 知识库 → 大模型兜底

**优势**：
- 降低API调用成本
- 提高响应速度（知识库查询更快）
- 保证答案准确性（知识库答案更可靠）

### 5.3 知识库检索算法

**实现位置**：`backend/knowledge_base.py` → `search()`

**算法**：Jaccard相似度 + 完全匹配加分

**计算步骤**：
1. 使用Jieba对查询和FAQ问题进行分词
2. 计算两个词集的交集和并集
3. Jaccard相似度 = 交集大小 / 并集大小
4. 如果存在完全匹配，相似度 + 0.3
5. 按相似度排序，返回top_k结果

**核心代码**：
```python
def search(self, query, top_k=3):
    query_words = set(jieba.cut(query.lower()))
    scores = []
    
    for faq_id, faq in self.faqs.items():
        question_words = set(jieba.cut(faq['question'].lower()))
        
        # Jaccard相似度
        intersection = len(query_words & question_words)
        union = len(query_words | question_words)
        similarity = intersection / union if union > 0 else 0
        
        # 完全匹配加分
        if query in faq['question'] or faq['question'] in query:
            similarity += 0.3
        
        scores.append((similarity, faq))
    
    scores.sort(key=lambda x: x[0], reverse=True)
    return [faq for score, faq in scores[:top_k] if score > 0]
```

### 5.4 对话上下文管理

**实现位置**：`backend/dialogue_manager.py`

**功能**：
1. **会话管理**：每个用户有独立的session_id
2. **历史存储**：对话历史持久化到JSON文件
3. **上下文提取**：提取最近N轮对话作为上下文
4. **长度限制**：限制历史记录长度，避免上下文过长

**核心函数**：
- `add_message()`：添加消息到历史
- `get_history()`：获取对话历史
- `get_context()`：获取格式化的上下文（用于大模型）
- `clear_history()`：清空历史记录

**上下文格式转换**：
```python
def get_context(self, session_id, max_turns=None):
    history = self.get_history(session_id, max_turns)
    context = []
    for msg in history:
        context.append({
            'role': msg['role'],  # 'user' 或 'bot'
            'content': msg['content']
        })
    return context
```

### 5.5 情感分析功能

**实现位置**：`backend/sentiment_analyzer.py` → `analyze()`

**技术方案**：
1. **SnowNLP基础分析**：使用SnowNLP库进行情感分析
2. **关键词增强**：定义积极/消极关键词，调整分数
3. **综合评分**：结合SnowNLP分数和关键词匹配
4. **情感分类**：根据分数划分为积极/中性/消极

**评分规则**：
- 分数 ≥ 0.7：积极
- 分数 ≤ 0.3：消极
- 其他：中性

**核心代码**：
```python
def analyze(self, text):
    # SnowNLP分析
    s = SnowNLP(text)
    snow_score = s.sentiments
    
    # 关键词增强
    positive_count = sum(1 for word in self.positive_words if word in text)
    negative_count = sum(1 for word in self.negative_words if word in text)
    
    # 综合评分
    if positive_count > negative_count:
        final_score = min(0.9, snow_score + 0.2)
    elif negative_count > positive_count:
        final_score = max(0.1, snow_score - 0.2)
    else:
        final_score = snow_score
    
    # 分类
    if final_score >= 0.7:
        sentiment = 'positive'
    elif final_score <= 0.3:
        sentiment = 'negative'
    else:
        sentiment = 'neutral'
```

### 5.6 Prompt设计与管理

**实现位置**：`backend/prompt_manager.py`

**设计思路**：
1. **模式化Prompt**：不同模式使用不同的系统提示词
2. **上下文注入**：将对话历史注入到Prompt中
3. **知识库信息注入**：问答/客服模式注入知识库信息
4. **时间信息注入**：添加当前日期时间，让大模型知道真实时间

**Prompt模板示例**（闲聊模式）：
```
你是一个友好、幽默的AI助手，擅长进行自然、流畅的闲聊对话。
你的特点：
- 回复自然、有趣，像朋友一样聊天
- 可以聊各种话题：生活、兴趣、娱乐、科技等
- 保持积极正面的态度
- 回复简洁明了，不要太长

【重要信息】
当前日期时间：2025年12月15日 星期一 14:30:25
当用户询问日期、时间、星期几等问题时，请使用上述真实日期时间信息回答。
```

**核心函数**：
- `build_messages()`：构建发送给大模型的消息列表
- `format_knowledge_base_info()`：格式化知识库信息
- `get_current_datetime_info()`：获取当前日期时间

### 5.7 WebSocket实时通信

**实现位置**：`backend/websocket_handler.py` + `frontend/static/js/app.js`

**后端事件**：
- `connect`：客户端连接
- `disconnect`：客户端断开
- `set_mode`：设置对话模式
- `message`：处理用户消息
- `get_history`：获取历史记录
- `clear_history`：清空历史记录

**前端事件**：
- `connect`：连接成功
- `response`：接收回复
- `error`：错误处理
- `mode_set`：模式切换确认

**消息处理流程**：
```python
@socketio.on('message')
def handle_message(data):
    session_id = data.get('session_id')
    user_message = data.get('message', '').strip()
    mode = dialogue_manager.get_mode(session_id)
    context = dialogue_manager.get_context(session_id)
    
    # NLP处理
    response_data = nlp_processor.process_message(
        user_message, mode=mode, history=context, session_id=session_id
    )
    
    # 保存历史
    dialogue_manager.add_message(session_id, 'user', user_message)
    dialogue_manager.add_message(session_id, 'bot', response_data['response'])
    
    # 发送回复
    emit('response', response_data)
```

---

## 🔌 接口调用说明

### 6.1 DeepSeek API调用

**接口地址**：`https://api.deepseek.com/v1/chat/completions`

**实现位置**：`backend/llm_client.py` → `chat()`

**请求格式**：
```python
headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {api_key}"
}

data = {
    "model": "deepseek-chat",
    "messages": [
        {"role": "system", "content": "系统提示词"},
        {"role": "user", "content": "用户消息1"},
        {"role": "assistant", "content": "助手回复1"},
        {"role": "user", "content": "用户消息2"}
    ],
    "temperature": 0.7,
    "max_tokens": 2000,
    "stream": False
}
```

**响应格式**：
```json
{
    "choices": [
        {
            "message": {
                "content": "模型回复内容"
            }
        }
    ]
}
```

**错误处理**：
- 401：API密钥无效
- 402：账户余额不足
- 429：请求频率过高
- 其他：网络错误或API异常

### 6.2 REST API接口

**基础URL**：`http://localhost:5000/api`

#### 6.2.1 健康检查
- **接口**：`GET /api/health`
- **功能**：检查服务是否正常运行
- **返回**：`{"status": "ok"}`

#### 6.2.2 获取对话模式
- **接口**：`GET /api/modes`
- **功能**：获取所有可用的对话模式
- **返回**：
```json
{
    "modes": [
        {"id": "chat", "name": "闲聊对话"},
        {"id": "qa", "name": "知识问答"},
        {"id": "service", "name": "客服咨询"}
    ]
}
```

#### 6.2.3 获取对话历史
- **接口**：`GET /api/history/<session_id>`
- **功能**：获取指定会话的对话历史
- **返回**：
```json
{
    "history": [
        {
            "role": "user",
            "content": "用户消息",
            "timestamp": "2025-12-15 10:00:00"
        },
        {
            "role": "bot",
            "content": "机器人回复",
            "timestamp": "2025-12-15 10:00:01"
        }
    ],
    "session_id": "session_xxx",
    "count": 2
}
```

#### 6.2.4 清空对话历史
- **接口**：`DELETE /api/history/<session_id>`
- **功能**：清空指定会话的对话历史
- **返回**：`{"status": "success"}`

#### 6.2.5 获取FAQ列表
- **接口**：`GET /api/knowledge/faq`
- **功能**：获取所有FAQ
- **返回**：
```json
{
    "faqs": [
        {
            "id": "1",
            "question": "问题",
            "answer": "答案",
            "category": "general"
        }
    ]
}
```

#### 6.2.6 添加FAQ
- **接口**：`POST /api/knowledge/faq`
- **功能**：添加新的FAQ
- **请求体**：
```json
{
    "question": "问题",
    "answer": "答案",
    "category": "general"
}
```
- **返回**：`{"id": "1", "status": "success"}`

#### 6.2.7 删除FAQ
- **接口**：`DELETE /api/knowledge/faq/<faq_id>`
- **功能**：删除指定的FAQ
- **返回**：`{"status": "success"}`

#### 6.2.8 批量导入FAQ
- **接口**：`POST /api/knowledge/import`
- **功能**：批量导入FAQ
- **请求体**：
```json
{
    "faqs": [
        {
            "question": "问题1",
            "answer": "答案1",
            "category": "general"
        },
        {
            "question": "问题2",
            "answer": "答案2",
            "category": "service"
        }
    ]
}
```
- **返回**：
```json
{
    "imported": 2,
    "total": 2,
    "status": "success"
}
```

### 6.3 WebSocket事件接口

**连接地址**：`ws://localhost:5000`

#### 6.3.1 客户端 → 服务器事件

**set_mode**：设置对话模式
```javascript
socket.emit('set_mode', {
    session_id: 'session_xxx',
    mode: 'chat'  // 'chat' | 'qa' | 'service'
});
```

**message**：发送消息
```javascript
socket.emit('message', {
    session_id: 'session_xxx',
    message: '用户消息内容'
});
```

**get_history**：获取历史记录
```javascript
socket.emit('get_history', {
    session_id: 'session_xxx'
});
```

**clear_history**：清空历史记录
```javascript
socket.emit('clear_history', {
    session_id: 'session_xxx'
});
```

#### 6.3.2 服务器 → 客户端事件

**connected**：连接成功
```javascript
socket.on('connected', (data) => {
    console.log(data.message);  // "连接成功"
});
```

**response**：接收回复
```javascript
socket.on('response', (data) => {
    console.log(data.response);      // 回复内容
    console.log(data.sentiment);      // 情感分析结果
    console.log(data.mode);           // 对话模式
    console.log(data.used_llm);       // 是否使用了大模型
});
```

**error**：错误信息
```javascript
socket.on('error', (data) => {
    console.error(data.message);
});
```

**mode_set**：模式切换确认
```javascript
socket.on('mode_set', (data) => {
    console.log(data.message);  // "已切换到闲聊对话模式"
});
```

---

## 💻 核心函数代码详解

### 7.1 应用初始化 (A负责)

**文件**：`app.py`

**核心函数**：`create_app()`

**功能**：
- 创建Flask应用实例
- 配置CORS跨域支持
- 初始化SocketIO（使用threading模式，兼容Python 3.13）
- 注册API蓝图
- 初始化WebSocket处理器
- 创建必要的目录结构

**代码**：
```python
def create_app():
    app = Flask(__name__, 
                static_folder='frontend/static',
                template_folder='frontend/templates')
    app.config.from_object(Config)
    
    CORS(app, resources={r"/*": {"origins": "*"}})
    socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')
    
    app.register_blueprint(api_bp, url_prefix='/api')
    init_websocket_handlers(socketio)
    
    os.makedirs('data', exist_ok=True)
    os.makedirs('models', exist_ok=True)
    
    @app.route('/')
    def index():
        from flask import render_template
        return render_template('index.html')
    
    return app, socketio
```

### 7.2 对话管理 (B负责)

**文件**：`backend/dialogue_manager.py`

#### 核心函数1：`add_message()`

**功能**：添加消息到对话历史

**参数**：
- `session_id`：会话ID
- `role`：角色（'user' 或 'bot'）
- `content`：消息内容

**实现逻辑**：
1. 检查会话是否存在，不存在则创建
2. 创建消息对象（包含role、content、timestamp）
3. 添加到历史记录列表
4. 限制历史记录长度（避免上下文过长）
5. 保存到文件

**代码**：
```python
def add_message(self, session_id, role, content):
    if 'history' not in self.sessions[session_id]:
        self.sessions[session_id]['history'] = []
    
    message = {
        'role': role,
        'content': content,
        'timestamp': self._get_timestamp()
    }
    
    self.sessions[session_id]['history'].append(message)
    
    # 限制历史记录长度
    max_length = Config.MAX_CONTEXT_LENGTH * 2
    if len(self.sessions[session_id]['history']) > max_length:
        self.sessions[session_id]['history'] = \
            self.sessions[session_id]['history'][-max_length:]
    
    self.save_history()
```

#### 核心函数2：`get_context()`

**功能**：获取格式化的上下文（用于大模型）

**参数**：
- `session_id`：会话ID
- `max_turns`：最大轮数（可选）

**返回**：格式化的消息列表，格式为 `[{"role": "user", "content": "..."}, ...]`

**代码**：
```python
def get_context(self, session_id, max_turns=None):
    history = self.get_history(session_id, max_turns)
    context = []
    
    for msg in history:
        context.append({
            'role': msg['role'],
            'content': msg['content']
        })
    
    return context
```

### 7.3 大模型调用 (B负责)

**文件**：`backend/llm_client.py`

#### 核心函数：`chat()`

**功能**：调用DeepSeek API进行对话

**参数**：
- `messages`：消息列表，格式为 `[{"role": "user", "content": "..."}, ...]`
- `temperature`：温度参数（默认0.7）
- `max_tokens`：最大token数（默认2000）

**返回**：模型回复内容（字符串），失败返回None

**实现逻辑**：
1. 检查API是否可用（密钥是否存在）
2. 构建HTTP请求头（包含Authorization）
3. 构建请求体（model、messages、temperature等）
4. 发送POST请求到DeepSeek API
5. 解析响应，提取回复内容
6. 错误处理（401、402、429等）

**代码**：
```python
def chat(self, messages, temperature=0.7, max_tokens=2000):
    if not self.enabled:
        return None
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {self.api_key}"
    }
    
    data = {
        "model": self.model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": False
    }
    
    try:
        response = requests.post(
            self.api_url,
            headers=headers,
            json=data,
            timeout=30
        )
        response.raise_for_status()
        
        result = response.json()
        if "choices" in result and len(result["choices"]) > 0:
            return result["choices"][0]["message"]["content"].strip()
        return None
    except requests.exceptions.HTTPError as e:
        # 错误处理...
        return None
```

### 7.4 NLP处理核心 (C负责)

**文件**：`backend/nlp_processor.py`

#### 核心函数：`process_message()`

**功能**：处理用户消息，生成回复

**参数**：
- `message`：用户消息
- `mode`：对话模式（'chat' | 'qa' | 'service'）
- `history`：对话历史上下文
- `session_id`：会话ID

**返回**：包含回复、情感分析结果、模式等信息的字典

**实现逻辑**：
1. 对用户消息进行情感分析
2. 格式化历史记录为大模型格式
3. 根据模式调用不同的处理函数
4. 返回回复和相关信息

**代码**：
```python
def process_message(self, message, mode='chat', history=None, session_id=None):
    # 情感分析
    sentiment_result = self.sentiment_analyzer.analyze(message)
    
    # 格式化上下文
    context = self._format_history_for_llm(history) if history else []
    
    # 根据模式生成回复
    if mode == 'qa':
        response = self._process_qa(message, context)
    elif mode == 'service':
        response = self._process_service(message, context)
    else:  # chat
        response = self._process_chat(message, context)
    
    return {
        'response': response,
        'sentiment': sentiment_result,
        'mode': mode,
        'used_llm': self.llm_client.is_available() and self._should_use_llm(mode, response)
    }
```

### 7.5 知识库检索 (C负责)

**文件**：`backend/knowledge_base.py`

#### 核心函数：`search()`

**功能**：搜索最相关的FAQ

**参数**：
- `query`：查询文本
- `top_k`：返回前k个结果（默认3）

**返回**：FAQ列表，按相似度排序

**算法**：Jaccard相似度 + 完全匹配加分

**代码**：
```python
def search(self, query, top_k=3):
    if not query:
        return []
    
    query_words = set(jieba.cut(query.lower()))
    scores = []
    
    for faq_id, faq in self.faqs.items():
        question = faq['question'].lower()
        question_words = set(jieba.cut(question))
        
        # Jaccard相似度
        intersection = len(query_words & question_words)
        union = len(query_words | question_words)
        similarity = intersection / union if union > 0 else 0
        
        # 完全匹配加分
        if query in question or question in query:
            similarity += 0.3
        
        scores.append((similarity, faq))
    
    # 按相似度排序
    scores.sort(key=lambda x: x[0], reverse=True)
    
    # 返回top_k结果
    results = [faq for score, faq in scores[:top_k] if score > 0]
    return results
```

### 7.6 Prompt构建 (C负责)

**文件**：`backend/prompt_manager.py`

#### 核心函数：`build_messages()`

**功能**：构建发送给大模型的消息列表

**参数**：
- `mode`：对话模式
- `user_message`：用户当前消息
- `context`：对话历史上下文
- `knowledge_base_info`：知识库相关信息（可选）

**返回**：格式化的消息列表

**实现逻辑**：
1. 获取对应模式的系统提示词
2. 添加当前日期时间信息
3. 如果是问答/客服模式，添加知识库信息
4. 添加历史对话上下文
5. 添加当前用户消息

**代码**：
```python
@classmethod
def build_messages(cls, mode, user_message, context=None, knowledge_base_info=None):
    messages = []
    
    # 系统提示词
    system_prompt = cls.SYSTEM_PROMPTS.get(mode, cls.SYSTEM_PROMPTS['chat'])
    
    # 添加日期时间信息
    current_datetime = cls.get_current_datetime_info()
    system_prompt += f"\n\n【重要信息】\n当前日期时间：{current_datetime}\n..."
    
    # 添加知识库信息（问答/客服模式）
    if mode in ['qa', 'service'] and knowledge_base_info:
        system_prompt += f"\n\n【知识库信息】\n{knowledge_base_info}\n..."
    
    messages.append({"role": "system", "content": system_prompt})
    
    # 历史上下文
    if context:
        for msg in context:
            if msg.get('role') in ['user', 'assistant']:
                messages.append({
                    "role": msg['role'],
                    "content": msg['content']
                })
    
    # 当前用户消息
    messages.append({"role": "user", "content": user_message})
    
    return messages
```

### 7.7 WebSocket消息处理 (B负责)

**文件**：`backend/websocket_handler.py`

#### 核心函数：`handle_message()`

**功能**：处理用户通过WebSocket发送的消息

**实现逻辑**：
1. 获取session_id和用户消息
2. 获取当前对话模式
3. 获取对话历史上下文
4. 调用NLP处理器生成回复
5. 保存对话历史（用户消息和机器人回复）
6. 通过WebSocket发送回复给客户端

**代码**：
```python
@socketio.on('message')
def handle_message(data):
    session_id = data.get('session_id')
    user_message = data.get('message', '').strip()
    
    if not user_message:
        emit('error', {'message': '消息不能为空'})
        return
    
    # 获取模式和上下文
    mode = dialogue_manager.get_mode(session_id)
    context = dialogue_manager.get_context(session_id, max_turns=Config.MAX_CONTEXT_LENGTH)
    
    # NLP处理
    try:
        response_data = nlp_processor.process_message(
            user_message, 
            mode=mode,
            history=context,
            session_id=session_id
        )
        
        # 保存历史
        dialogue_manager.add_message(session_id, 'user', user_message)
        dialogue_manager.add_message(session_id, 'bot', response_data['response'])
        
        # 发送回复
        emit('response', response_data)
    except Exception as e:
        emit('error', {'message': '处理消息时出错，请稍后重试'})
```

### 7.8 前端WebSocket通信 (D负责)

**文件**：`frontend/static/js/app.js`

#### 核心函数：`sendMessage()`

**功能**：发送用户消息到服务器

**实现逻辑**：
1. 获取用户输入的消息
2. 验证消息不为空
3. 显示用户消息到聊天界面
4. 通过WebSocket发送消息
5. 显示"正在输入"提示
6. 清空输入框

**代码**：
```javascript
sendMessage() {
    const messageInput = document.getElementById('messageInput');
    const message = messageInput.value.trim();
    
    if (!message) return;
    
    // 显示用户消息
    this.addMessage('user', message);
    
    // 发送到服务器
    this.socket.emit('message', {
        session_id: this.sessionId,
        message: message
    });
    
    // 显示"正在输入"
    this.showTypingIndicator();
    
    // 清空输入框
    messageInput.value = '';
}
```

#### 核心函数：`handleResponse()`

**功能**：处理服务器返回的回复

**实现逻辑**：
1. 隐藏"正在输入"提示
2. 显示机器人回复
3. 更新情感分析显示
4. 更新对话统计
5. 绘制情感分析图表

**代码**：
```javascript
handleResponse(data) {
    this.hideTypingIndicator();
    
    // 显示回复
    this.addMessage('bot', data.response);
    
    // 更新情感分析
    if (data.sentiment) {
        this.updateSentiment(data.sentiment);
        this.sentimentHistory.push(data.sentiment);
        this.drawSentimentChart();
    }
    
    // 更新统计
    this.messageCount++;
    this.updateStats();
}
```

---

## 🔄 系统运行流程

### 8.1 系统启动流程

```
1. 运行 app.py
   ↓
2. 加载配置 (config.py)
   - 读取环境变量
   - 设置API密钥
   - 配置路径和参数
   ↓
3. 创建Flask应用 (create_app())
   - 初始化Flask实例
   - 配置CORS
   - 初始化SocketIO
   ↓
4. 注册模块
   - 注册API蓝图 (routes.py)
   - 初始化WebSocket处理器 (websocket_handler.py)
   ↓
5. 加载数据
   - 加载FAQ知识库 (knowledge_base.py)
   - 加载对话历史 (dialogue_manager.py)
   ↓
6. 启动服务器
   - 监听 0.0.0.0:5000
   - 等待客户端连接
```

### 8.2 用户对话流程

```
用户打开浏览器
   ↓
访问 http://localhost:5000
   ↓
前端加载 (index.html + app.js)
   ↓
建立WebSocket连接
   ↓
用户选择对话模式
   ↓
用户输入消息
   ↓
前端发送WebSocket消息 ('message'事件)
   ↓
后端接收消息 (websocket_handler.py)
   ↓
获取对话模式和上下文 (dialogue_manager.py)
   ↓
NLP处理 (nlp_processor.py)
   ├─ 情感分析 (sentiment_analyzer.py)
   └─ 根据模式路由
       ├─ 闲聊模式 → 调用大模型
       ├─ 问答模式 → 知识库搜索 → 大模型兜底
       └─ 客服模式 → 关键词匹配 → 知识库 → 大模型兜底
   ↓
生成回复
   ↓
保存对话历史 (dialogue_manager.py)
   ↓
WebSocket返回回复 ('response'事件)
   ↓
前端显示回复 (app.js)
   ├─ 显示消息
   ├─ 更新情感分析
   └─ 更新统计信息
```

### 8.3 知识库检索流程

```
用户提问
   ↓
知识库搜索 (knowledge_base.py → search())
   ├─ Jieba分词
   ├─ 计算Jaccard相似度
   ├─ 完全匹配加分
   └─ 排序返回top_k
   ↓
判断是否有结果
   ├─ 有结果 → 返回知识库答案
   └─ 无结果 → 调用大模型
       ├─ 构建Prompt (prompt_manager.py)
       ├─ 调用DeepSeek API (llm_client.py)
       └─ 返回大模型回复
```

---

## 📦 技术栈与依赖

### 9.1 Python依赖

| 包名 | 版本 | 用途 |
|------|------|------|
| flask | 3.0.0 | Web框架 |
| flask-socketio | 5.3.6 | WebSocket支持 |
| flask-cors | 4.0.0 | 跨域支持 |
| jieba | 0.42.1 | 中文分词 |
| snownlp | 0.12.3 | 情感分析 |
| requests | ≥2.31.0 | HTTP请求 |
| python-dotenv | 1.0.0 | 环境变量管理 |
| numpy | ≥1.26.0 | 数值计算（SnowNLP依赖） |
| pandas | ≥2.0.3 | 数据处理（SnowNLP依赖） |

### 9.2 前端技术

- **HTML5**：页面结构
- **CSS3**：样式和布局
- **JavaScript (ES6+)**：交互逻辑
- **Socket.IO客户端**：WebSocket通信
- **Canvas API**：图表绘制

### 9.3 外部服务

- **DeepSeek API**：大语言模型服务
  - 接口地址：`https://api.deepseek.com/v1/chat/completions`
  - 模型：`deepseek-chat`
  - 认证方式：Bearer Token

---

## 🚀 安装与部署

### 10.1 环境要求

- Python 3.8+
- pip 包管理器
- 现代浏览器（Chrome、Firefox、Edge等）

### 10.2 安装步骤

#### 步骤1：克隆项目
```bash
git clone <项目地址>
cd dazuoye
```

#### 步骤2：安装依赖
```bash
pip install -r requirements.txt
```

#### 步骤3：配置环境变量

创建 `.env` 文件：
```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

编辑 `.env` 文件，填入DeepSeek API密钥：
```env
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_MODEL=deepseek-chat
USE_DEEPSEEK=true
SECRET_KEY=your_secret_key_here
```

**获取DeepSeek API密钥**：
1. 访问 https://platform.deepseek.com/
2. 注册/登录账号
3. 在控制台创建API密钥
4. 将密钥填入 `.env` 文件

#### 步骤4：运行应用

```bash
python app.py
```

或者使用提供的脚本：
```bash
# Windows
run.bat

# Linux/Mac
bash run.sh
```

#### 步骤5：访问系统

打开浏览器访问：`http://localhost:5000`

### 10.3 数据文件说明

- `data/faq.json`：FAQ知识库数据（JSON格式）
- `data/dialogue_history.json`：对话历史记录（JSON格式）

首次运行会自动创建这些文件。

---

## ✨ 项目亮点

### 11.1 技术亮点

1. **智能路由策略**：知识库优先，大模型兜底，降低API调用成本
2. **上下文感知**：支持多轮对话，保持对话连贯性
3. **多模式支持**：三种对话模式，适应不同场景需求
4. **实时通信**：WebSocket双向实时通信，用户体验流畅
5. **情感分析**：实时分析用户情感，可视化展示

### 11.2 架构亮点

1. **模块化设计**：职责清晰，便于维护和扩展
2. **前后端分离**：前端专注UI，后端专注业务逻辑
3. **可扩展性**：预留接口，便于集成其他大模型
4. **错误处理**：完善的错误处理和用户提示

### 11.3 功能亮点

1. **知识库管理**：支持FAQ增删改查，批量导入
2. **历史管理**：对话历史持久化，支持多会话管理
3. **情感可视化**：Canvas绘制情感分析图表
4. **响应式设计**：适配不同屏幕尺寸

---

## 🔮 未来扩展

### 12.1 功能扩展

1. **语音输入输出**：集成Web Speech API，支持语音对话
2. **多语言支持**：扩展语言处理能力，支持多语言对话
3. **用户认证**：添加用户登录系统，支持多用户
4. **数据分析**：更详细的对话统计分析，生成报告
5. **模型切换**：支持切换不同的大语言模型（GPT、Claude等）

### 12.2 技术优化

1. **向量数据库**：使用向量数据库（如Milvus）优化知识库检索
2. **缓存机制**：添加Redis缓存，提高响应速度
3. **数据库**：使用MySQL/PostgreSQL替代JSON文件存储
4. **微服务架构**：拆分为多个微服务，提高可扩展性
5. **容器化部署**：使用Docker容器化部署

### 12.3 业务扩展

1. **微信接入**：使用微信公众号API，支持微信对话
2. **企业集成**：提供API接口，支持企业系统集成
3. **知识图谱**：构建知识图谱，提供更智能的问答
4. **个性化推荐**：基于用户历史，提供个性化回复

---

## 📝 总结

本项目是一个功能完整、架构清晰的多场景智能对话机器人系统。通过合理的模块划分和团队协作，实现了以下核心功能：

1. ✅ **多模式对话**：支持闲聊、问答、客服三种场景
2. ✅ **智能路由**：知识库优先，大模型兜底
3. ✅ **上下文管理**：支持多轮对话，保持连贯性
4. ✅ **情感分析**：实时分析用户情感，可视化展示
5. ✅ **知识库管理**：FAQ增删改查，批量导入
6. ✅ **实时通信**：WebSocket双向实时通信
7. ✅ **历史管理**：对话历史持久化，多会话管理

项目采用Flask + WebSocket + DeepSeek API的技术栈，实现了前后端分离的架构设计。通过模块化的代码组织和清晰的接口定义，保证了代码的可维护性和可扩展性。

---

## 📞 联系方式

如有问题或建议，请联系项目团队：

- **A - 项目负责人**：架构设计、模块整合
- **B - 后端开发**：对话逻辑、上下文管理
- **C - NLP工程**：知识库、情感分析
- **D - 前端开发**：界面、WebSocket客户端

---

## 📄 许可证

本项目仅用于学习和研究目的。

---

**项目完成时间**：2025年12月

**最后更新**：2025年12月15日
