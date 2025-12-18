// 前端JavaScript - D: 前端开发
// 界面、WebSocket客户端

class ChatApp {
    constructor() {
        this.socket = null; // Socket.IO客户端实例
        this.sessionId = this.generateSessionId(); // 当前会话ID
        this.currentMode = 'chat'; // 默认对话模式
        this.messageCount = 0; // 累计消息数
        this.sentimentHistory = []; // 情感分析历史
        
        this.init(); // 初始化应用
    }
    
    generateSessionId() {
        // 尝试从localStorage恢复上次的sessionId
        const savedSessionId = localStorage.getItem('lastSessionId');
        if (savedSessionId) {
            return savedSessionId;
        }
        // 生成新的sessionId
        const newSessionId = 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
        localStorage.setItem('lastSessionId', newSessionId);
        return newSessionId;
    }
    
    init() {
        this.initSocket(); // 建立WebSocket连接
        this.initEventListeners(); // 绑定UI事件
        this.loadFAQs(); // 拉取FAQ列表
        // 页面加载时自动加载当前会话的历史记录
        this.loadCurrentHistory();
        // 加载历史会话列表
        this.loadSessions();
    }
    
    loadCurrentHistory() {
        // 延迟加载，确保WebSocket已连接
        setTimeout(() => {
            fetch(`/api/history/${this.sessionId}`)
                .then(res => {
                    if (!res.ok) {
                        throw new Error(`HTTP ${res.status}: ${res.statusText}`);
                    }
                    return res.json();
                })
                .then(data => {
                    if (data.history && data.history.length > 0) {
                        this.displayHistory(data.history);
                        this.addSystemMessage(`已加载 ${data.history.length} 条历史记录`);
                    } else {
                        console.log('当前会话没有历史记录');
                        // 不显示提示，因为页面刚加载时这是正常的
                    }
                })
                .catch(error => {
                    console.error('加载历史记录失败:', error);
                    this.addSystemMessage('加载历史记录失败: ' + error.message);
                });
        }, 500);
    }
    
    loadCurrentHistoryWithFeedback() {
        console.log('开始加载历史记录，sessionId:', this.sessionId);
        
        // 显示加载提示
        this.addSystemMessage('正在加载历史记录...');
        
        // 立即加载，不延迟
        const url = `/api/history/${this.sessionId}`;
        console.log('请求URL:', url);
        
        fetch(url)
            .then(res => {
                console.log('API响应状态:', res.status);
                if (!res.ok) {
                    throw new Error(`HTTP ${res.status}: ${res.statusText}`);
                }
                return res.json();
            })
            .then(data => {
                console.log('API返回数据:', data);
                if (data.history && data.history.length > 0) {
                    this.displayHistory(data.history);
                    this.addSystemMessage(`✅ 成功加载 ${data.count || data.history.length} 条历史记录`);
                } else {
                    this.addSystemMessage('ℹ️ 当前会话没有历史记录\n💡 提示：右侧"历史会话"面板可以查看和加载其他会话的历史记录');
                }
            })
            .catch(error => {
                console.error('加载历史记录失败:', error);
                this.addSystemMessage('❌ 加载历史记录失败: ' + error.message);
                alert('加载历史记录失败:\n' + error.message + '\n\n请检查：\n1. 服务器是否正常运行\n2. 网络连接是否正常\n3. 控制台查看详细错误信息');
            });
    }
    
    initSocket() {
        // 连接WebSocket
        this.socket = io();
        
        this.socket.on('connect', () => {
            console.log('WebSocket连接成功');
            this.addSystemMessage('已连接到服务器');
        });
        
        this.socket.on('connected', (data) => {
            console.log('服务器确认连接:', data);
        });
        
        this.socket.on('response', (data) => {
            this.handleResponse(data);
        });
        
        this.socket.on('error', (data) => {
            this.addSystemMessage('错误: ' + data.message);
        });
        
        this.socket.on('mode_set', (data) => {
            this.addSystemMessage(data.message);
        });
        
        this.socket.on('history', (data) => {
            this.displayHistory(data.history);
        });
    }
    
    initEventListeners() {
        // 发送消息
        const sendButton = document.getElementById('sendButton');
        const messageInput = document.getElementById('messageInput');
        
        sendButton.addEventListener('click', () => this.sendMessage());
        messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.sendMessage();
            }
        });
        
        // 模式切换
        const modeSelect = document.getElementById('modeSelect');
        modeSelect.addEventListener('change', (e) => {
            this.changeMode(e.target.value);
        });
        
        // 加载历史
        const loadHistoryBtn = document.getElementById('loadHistoryBtn');
        if (loadHistoryBtn) {
            loadHistoryBtn.addEventListener('click', (e) => {
                e.preventDefault();
                console.log('加载历史按钮被点击，sessionId:', this.sessionId);
                this.loadCurrentHistoryWithFeedback();
            });
            console.log('加载历史按钮事件监听器已绑定');
        } else {
            console.error('❌ 找不到 loadHistoryBtn 元素，请检查HTML');
        }
        
        // 清空历史
        document.getElementById('clearHistoryBtn').addEventListener('click', () => {
            this.clearHistory();
        });
        
        // 导出历史
        document.getElementById('exportHistoryBtn').addEventListener('click', () => {
            this.exportHistory();
        });
        
        // FAQ管理
        document.getElementById('addFaqBtn').addEventListener('click', () => {
            this.showFaqModal();
        });
        
        document.getElementById('importFaqBtn').addEventListener('click', () => {
            this.importFAQs();
        });
        
        // 历史会话
        document.getElementById('refreshSessionsBtn').addEventListener('click', () => {
            this.loadSessions();
        });
        
        // 模态框
        const modal = document.getElementById('faqModal');
        const closeBtn = modal.querySelector('.close');
        closeBtn.addEventListener('click', () => {
            modal.style.display = 'none';
        });
        
        window.addEventListener('click', (e) => {
            if (e.target === modal) {
                modal.style.display = 'none';
            }
        });
        
        // FAQ表单提交
        document.getElementById('faqForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.submitFaq();
        });
    }
    
    sendMessage() {
        const input = document.getElementById('messageInput');
        const message = input.value.trim();
        
        if (!message) return;
        
        // 显示用户消息
        this.addMessage('user', message);
        input.value = '';
        
        // 发送到服务器
        this.socket.emit('message', {
            session_id: this.sessionId,
            message: message
        });
    }
    
    handleResponse(data) {
        // 显示机器人回复
        this.addMessage('bot', data.response, data.sentiment);
        
        // 更新情感分析
        if (data.sentiment) {
            this.updateSentimentDisplay(data.sentiment);
        }
        
        // 更新统计
        this.messageCount++;
        this.updateStats();
    }
    
    addMessage(role, content, sentiment = null) {
        const messagesContainer = document.getElementById('chatMessages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${role}`;
        
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        contentDiv.textContent = content;
        
        const metaDiv = document.createElement('div');
        metaDiv.className = 'message-meta';
        
        if (sentiment) {
            const badge = document.createElement('span');
            badge.className = `sentiment-badge ${sentiment.sentiment}`;
            badge.textContent = sentiment.label + ' ' + (sentiment.score * 100).toFixed(0) + '%';
            metaDiv.appendChild(badge);
        }
        
        const time = new Date().toLocaleTimeString();
        metaDiv.appendChild(document.createTextNode(time));
        
        messageDiv.appendChild(contentDiv);
        messageDiv.appendChild(metaDiv);
        
        // 移除欢迎消息
        const welcomeMsg = messagesContainer.querySelector('.welcome-message');
        if (welcomeMsg) {
            welcomeMsg.remove();
        }
        
        messagesContainer.appendChild(messageDiv);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }
    
    addSystemMessage(message) {
        const messagesContainer = document.getElementById('chatMessages');
        const messageDiv = document.createElement('div');
        messageDiv.className = 'message bot';
        messageDiv.style.opacity = '0.7';
        
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        contentDiv.textContent = '💡 ' + message;
        
        messageDiv.appendChild(contentDiv);
        messagesContainer.appendChild(messageDiv);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }
    
    changeMode(mode) {
        this.currentMode = mode;
        this.socket.emit('set_mode', {
            session_id: this.sessionId,
            mode: mode
        });
        this.addSystemMessage(`已切换到${this.getModeName(mode)}模式`);
    }
    
    getModeName(mode) {
        const names = {
            'chat': '闲聊对话',
            'qa': '知识问答',
            'service': '客服咨询'
        };
        return names[mode] || mode;
    }
    
    clearHistory() {
        if (confirm('确定要清空对话历史吗？')) {
            this.socket.emit('clear_history', {
                session_id: this.sessionId
            });
            
            const messagesContainer = document.getElementById('chatMessages');
            messagesContainer.innerHTML = '<div class="welcome-message"><p>👋 欢迎使用智能对话机器人！</p><p>请选择对话模式开始聊天</p></div>';
            
            this.messageCount = 0;
            this.sentimentHistory = [];
            this.updateStats();
            this.updateSentimentDisplay(null);
        }
    }
    
    exportHistory() {
        fetch(`/api/history/${this.sessionId}`)
            .then(res => res.json())
            .then(data => {
                if (!data.history || data.history.length === 0) {
                    alert('当前会话没有历史记录可导出');
                    return;
                }
                
                // 添加导出元数据
                const exportData = {
                    session_id: this.sessionId,
                    export_time: new Date().toISOString(),
                    total_messages: data.history.length,
                    history: data.history
                };
                
                const content = JSON.stringify(exportData, null, 2);
                const blob = new Blob([content], { type: 'application/json' });
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `chat_history_${this.sessionId}_${Date.now()}.json`;
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                URL.revokeObjectURL(url);
            })
            .catch(error => {
                console.error('导出历史失败:', error);
                alert('导出失败: ' + error.message);
            });
    }
    
    updateSentimentDisplay(sentiment) {
        if (!sentiment) return;
        
        this.sentimentHistory.push(sentiment);
        
        const display = document.getElementById('sentimentDisplay');
        display.innerHTML = `
            <div class="sentiment-item">
                <span>当前情感:</span>
                <span class="sentiment-score ${sentiment.sentiment}">${sentiment.label}</span>
            </div>
            <div class="sentiment-item">
                <span>情感得分:</span>
                <span class="sentiment-score">${(sentiment.score * 100).toFixed(1)}%</span>
            </div>
        `;
        
        // 绘制情感趋势图
        this.drawSentimentChart();
    }
    
    drawSentimentChart() {
        const canvas = document.getElementById('sentimentChart');
        const ctx = canvas.getContext('2d');
        const width = canvas.width;
        const height = canvas.height;
        
        // 清空画布
        ctx.clearRect(0, 0, width, height);
        
        if (this.sentimentHistory.length === 0) return;
        
        // 只显示最近20条
        const recentHistory = this.sentimentHistory.slice(-20);
        const stepX = width / (recentHistory.length - 1 || 1);
        
        ctx.strokeStyle = '#667eea';
        ctx.lineWidth = 2;
        ctx.beginPath();
        
        recentHistory.forEach((sentiment, index) => {
            const x = index * stepX;
            const y = height - (sentiment.score * height);
            
            if (index === 0) {
                ctx.moveTo(x, y);
            } else {
                ctx.lineTo(x, y);
            }
        });
        
        ctx.stroke();
        
        // 绘制平均线
        const avgScore = recentHistory.reduce((sum, s) => sum + s.score, 0) / recentHistory.length;
        ctx.strokeStyle = '#999';
        ctx.lineWidth = 1;
        ctx.setLineDash([5, 5]);
        ctx.beginPath();
        ctx.moveTo(0, height - avgScore * height);
        ctx.lineTo(width, height - avgScore * height);
        ctx.stroke();
        ctx.setLineDash([]);
    }
    
    updateStats() {
        document.getElementById('messageCount').textContent = this.messageCount;
        
        if (this.sentimentHistory.length > 0) {
            const avgScore = this.sentimentHistory.reduce((sum, s) => sum + s.score, 0) / this.sentimentHistory.length;
            document.getElementById('avgSentiment').textContent = (avgScore * 100).toFixed(1) + '%';
        }
    }
    
    async loadFAQs() {
        try {
            const response = await fetch('/api/knowledge/faq');
            const data = await response.json();
            this.displayFAQs(data.faqs);
        } catch (error) {
            console.error('加载FAQ失败:', error);
        }
    }
    
    displayFAQs(faqs) {
        const faqList = document.getElementById('faqList');
        faqList.innerHTML = '';
        
        if (faqs.length === 0) {
            faqList.innerHTML = '<p style="text-align: center; color: #999; padding: 20px;">暂无FAQ</p>';
            return;
        }
        
        faqs.forEach((faq) => {
            const faqDiv = document.createElement('div');
            faqDiv.className = 'faq-item';
            const faqId = faq.id || faq.question; // 兼容处理
            faqDiv.innerHTML = `
                <div class="faq-question">Q: ${faq.question}</div>
                <div class="faq-answer">A: ${faq.answer}</div>
                <div class="faq-actions">
                    <button class="delete-btn" onclick="app.deleteFaq('${faqId}')">删除</button>
                </div>
            `;
            faqList.appendChild(faqDiv);
        });
    }
    
    showFaqModal() {
        document.getElementById('faqModal').style.display = 'block';
    }
    
    async submitFaq() {
        const question = document.getElementById('faqQuestion').value;
        const answer = document.getElementById('faqAnswer').value;
        const category = document.getElementById('faqCategory').value;
        
        try {
            const response = await fetch('/api/knowledge/faq', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ question, answer, category })
            });
            
            if (response.ok) {
                alert('FAQ添加成功！');
                document.getElementById('faqForm').reset();
                document.getElementById('faqModal').style.display = 'none';
                this.loadFAQs();
            } else {
                alert('添加失败，请重试');
            }
        } catch (error) {
            console.error('添加FAQ失败:', error);
            alert('添加失败: ' + error.message);
        }
    }
    
    async deleteFaq(faqId) {
        if (confirm('确定要删除这个FAQ吗？')) {
            try {
                const response = await fetch(`/api/knowledge/faq/${faqId}`, {
                    method: 'DELETE'
                });
                
                if (response.ok) {
                    alert('FAQ删除成功！');
                    this.loadFAQs();
                } else {
                    const data = await response.json();
                    alert('删除失败: ' + (data.error || '未知错误'));
                }
            } catch (error) {
                console.error('删除FAQ失败:', error);
                alert('删除失败: ' + error.message);
            }
        }
    }
    
    importFAQs() {
        const input = document.createElement('input');
        input.type = 'file';
        input.accept = '.json';
        input.onchange = async (e) => {
            const file = e.target.files[0];
            if (!file) return;
            
            try {
                const text = await file.text();
                let data;
                
                try {
                    data = JSON.parse(text);
                } catch (parseError) {
                    alert('文件格式错误: JSON解析失败\n' + parseError.message);
                    return;
                }
                
                // 支持两种格式：直接数组 或 包含faqs字段的对象
                const faqs = Array.isArray(data) ? data : (data.faqs || []);
                
                if (faqs.length === 0) {
                    alert('文件中没有找到FAQ数据！\n请确保文件格式正确：\n[\n  {"question": "...", "answer": "...", "category": "..."},\n  ...\n]');
                    return;
                }
                
                console.log('准备导入FAQ:', faqs.length, '条');
                
                const response = await fetch('/api/knowledge/import', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ faqs })
                });
                
                const result = await response.json();
                
                if (response.ok) {
                    let message = `成功导入 ${result.imported}/${result.total} 条FAQ！`;
                    if (result.errors && result.errors.length > 0) {
                        message += '\n\n部分FAQ导入失败:\n' + result.errors.slice(0, 3).join('\n');
                    }
                    alert(message);
                    this.loadFAQs();
                } else {
                    alert('导入失败: ' + (result.error || '未知错误'));
                }
            } catch (error) {
                console.error('导入FAQ错误:', error);
                alert('导入失败: ' + error.message);
            }
        };
        input.click();
    }
    
    displayHistory(history) {
        const messagesContainer = document.getElementById('chatMessages');
        messagesContainer.innerHTML = '';
        
        if (!history || history.length === 0) {
            messagesContainer.innerHTML = '<div class="welcome-message"><p>👋 欢迎使用智能对话机器人！</p><p>请选择对话模式开始聊天</p></div>';
            return;
        }
        
        history.forEach(msg => {
            // 处理role字段：可能是'user', 'bot', 'assistant'
            let role = msg.role;
            if (role === 'assistant' || role === 'bot') {
                role = 'bot';
            }
            this.addMessage(role, msg.content);
        });
        
        // 更新消息计数
        this.messageCount = history.length;
        this.updateStats();
        
        // 滚动到底部
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }
    
    async loadSessions() {
        try {
            const response = await fetch('/api/sessions');
            const data = await response.json();
            this.displaySessions(data.sessions || []);
        } catch (error) {
            console.error('加载会话列表失败:', error);
            const sessionsList = document.getElementById('sessionsList');
            if (sessionsList) {
                sessionsList.innerHTML = '<p style="color: #999; text-align: center;">加载失败</p>';
            }
        }
    }
    
    displaySessions(sessions) {
        const sessionsList = document.getElementById('sessionsList');
        if (!sessionsList) return;
        
        if (sessions.length === 0) {
            sessionsList.innerHTML = '<p style="color: #999; text-align: center; padding: 20px;">暂无历史会话<br/><small style="font-size: 11px;">开始对话后，会话会自动保存</small></p>';
            return;
        }
        
        sessionsList.innerHTML = '';
        
        sessions.forEach(session => {
            const sessionDiv = document.createElement('div');
            sessionDiv.className = 'session-item';
            
            const modeNames = {
                'chat': '闲聊',
                'qa': '问答',
                'service': '客服'
            };
            const modeName = modeNames[session.mode] || session.mode;
            
            sessionDiv.innerHTML = `
                <div class="session-info">
                    <div class="session-preview">${this.escapeHtml(session.preview || '无预览')}...</div>
                    <div class="session-meta">
                        <span>${session.message_count}条消息</span>
                        <span>${modeName}</span>
                        <span>${session.last_message_time ? session.last_message_time.split(' ')[0] : ''}</span>
                    </div>
                </div>
                <div class="session-actions">
                    <button class="load-session-btn" onclick="app.loadSession('${session.session_id}')">加载</button>
                </div>
            `;
            sessionsList.appendChild(sessionDiv);
        });
    }
    
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
    
    loadSession(sessionId) {
        // 切换到指定会话
        this.sessionId = sessionId;
        // 保存到localStorage，下次刷新页面时恢复
        localStorage.setItem('lastSessionId', sessionId);
        
        // 重置统计
        this.messageCount = 0;
        this.sentimentHistory = [];
        this.updateStats();
        
        // 加载该会话的历史记录
        this.addSystemMessage('正在加载历史会话...');
        fetch(`/api/history/${sessionId}`)
            .then(res => {
                if (!res.ok) {
                    throw new Error(`HTTP ${res.status}: ${res.statusText}`);
                }
                return res.json();
            })
            .then(data => {
                if (data.history && data.history.length > 0) {
                    this.displayHistory(data.history);
                    this.addSystemMessage(`✅ 已加载历史会话 (${data.count || data.history.length}条消息)`);
                } else {
                    this.addSystemMessage('ℹ️ 该会话没有历史记录');
                }
            })
            .catch(error => {
                console.error('加载会话失败:', error);
                this.addSystemMessage('❌ 加载会话失败: ' + error.message);
                alert('加载会话失败:\n' + error.message);
            });
    }
}

// 初始化应用
const app = new ChatApp();

