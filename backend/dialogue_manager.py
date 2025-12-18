"""
对话管理器 - B: 后端开发
对话逻辑、上下文管理
"""
from collections import defaultdict  # 提供带默认值的dict
from config import Config  # 引入全局配置
import json  # JSON读写
import os  # 文件路径操作

class DialogueManager:
    """管理对话历史和上下文"""
    
    def __init__(self):
        self.sessions = defaultdict(dict)  # 存储每个会话的消息与元数据
        self.modes = defaultdict(lambda: Config.DEFAULT_MODE)  # 记录会话对应的模式
        self.history_file = 'data/dialogue_history.json'  # 历史记录文件路径
        self.load_history()  # 启动时加载已有记录
    
    def set_mode(self, session_id, mode):
        """设置对话模式"""
        if mode in ['chat', 'qa', 'service']:
            self.modes[session_id] = mode  # 更新指定会话的模式
    
    def get_mode(self, session_id):
        """获取对话模式"""
        return self.modes[session_id]  # 返回默认或已设置的模式
    
    def add_message(self, session_id, role, content):
        """添加消息到历史记录"""
        if 'history' not in self.sessions[session_id]:
            self.sessions[session_id]['history'] = []  # 初始化历史列表
        
        message = {
            'role': role,  # 标记消息角色
            'content': content,  # 消息内容
            'timestamp': self._get_timestamp()  # 生成时间戳
        }
        
        self.sessions[session_id]['history'].append(message)  # 追加消息
        
        # 限制历史记录长度
        max_length = Config.MAX_CONTEXT_LENGTH * 2  # 用户+机器人消息对
        if len(self.sessions[session_id]['history']) > max_length:
            self.sessions[session_id]['history'] = \
                self.sessions[session_id]['history'][-max_length:]  # 仅保留最近记录
        
        self.save_history()  # 每次写入后持久化
    
    def get_history(self, session_id, max_turns=None):
        """获取对话历史"""
        history = self.sessions[session_id].get('history', [])  # 返回列表或空列表
        
        if max_turns:
            # 返回最近N轮对话
            return history[-max_turns * 2:] if len(history) > max_turns * 2 else history
        
        return history
    
    def get_context(self, session_id, max_turns=None):
        """获取上下文（用于NLP处理）"""
        history = self.get_history(session_id, max_turns)  # 获取原始历史
        context = []
        
        for msg in history:
            context.append({
                'role': msg['role'],  # 保留角色
                'content': msg['content']  # 保留内容
            })
        
        return context  # 返回格式化后的上下文
    
    def clear_history(self, session_id):
        """清空对话历史"""
        if session_id in self.sessions:
            self.sessions[session_id]['history'] = []  # 将历史置空
        self.save_history()  # 同步到磁盘
    
    def _get_timestamp(self):
        """获取时间戳"""
        from datetime import datetime  # 局部导入避免模块级依赖
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')  # 标准格式
    
    def save_history(self):
        """保存历史记录到文件"""
        try:
            # 确保sessions是可序列化的
            sessions_data = {}
            for k, v in self.sessions.items():
                if isinstance(v, dict):
                    sessions_data[k] = v  # 仅保留字典内容
                else:
                    sessions_data[k] = {}  # 兜底转换
            
            data = {
                'sessions': sessions_data,  # 会话历史
                'modes': dict(self.modes)  # 模式字典
            }
            os.makedirs(os.path.dirname(self.history_file), exist_ok=True)  # 确保目录存在
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)  # 写入JSON
        except Exception as e:
            print(f'保存历史记录失败: {str(e)}')
    
    def get_all_sessions(self):
        """获取所有会话列表（用于历史记录选择）"""
        sessions_list = []
        for session_id, session_data in self.sessions.items():
            history = session_data.get('history', [])
            if history:
                # 获取第一条和最后一条消息的时间
                first_msg = history[0] if history else None
                last_msg = history[-1] if history else None
                
                sessions_list.append({
                    'session_id': session_id,
                    'message_count': len(history),  # 消息数量
                    'first_message_time': first_msg.get('timestamp', '') if first_msg else '',
                    'last_message_time': last_msg.get('timestamp', '') if last_msg else '',
                    'mode': self.modes.get(session_id, Config.DEFAULT_MODE),  # 当前模式
                    'preview': first_msg.get('content', '')[:50] if first_msg else ''  # 预览内容
                })
        
        # 按最后消息时间排序（最新的在前）
        sessions_list.sort(key=lambda x: x['last_message_time'], reverse=True)
        return sessions_list
    
    def load_history(self):
        """从文件加载历史记录"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)  # 读取序列化数据
                    self.sessions = defaultdict(dict, data.get('sessions', {}))
                    self.modes = defaultdict(lambda: Config.DEFAULT_MODE, 
                                            data.get('modes', {}))
            except Exception as e:
                print(f'加载历史记录失败: {str(e)}')

