"""
WebSocket处理器 - B: 后端开发
对话逻辑、上下文
"""
from flask import request  # 获取客户端连接信息
from flask_socketio import emit, join_room, leave_room  # Socket.IO工具
from backend.dialogue_manager import DialogueManager  # 会话管理
from backend.nlp_processor import NLPProcessor  # NLP处理器
from config import Config  # 配置

dialogue_manager = DialogueManager()  # 全局对话管理实例
nlp_processor = NLPProcessor()  # 全局NLP处理实例

def init_websocket_handlers(socketio):
    """初始化WebSocket处理器"""
    
    @socketio.on('connect')
    def handle_connect():
        """客户端连接"""
        print(f'客户端已连接: {request.sid}')
        emit('connected', {'message': '连接成功'})  # 通知客户端已建立连接
    
    @socketio.on('disconnect')
    def handle_disconnect():
        """客户端断开连接"""
        print(f'客户端已断开: {request.sid}')
    
    @socketio.on('set_mode')
    def handle_set_mode(data):
        """设置对话模式"""
        session_id = data.get('session_id')
        mode = data.get('mode', 'chat')
        
        dialogue_manager.set_mode(session_id, mode)  # 更新会话模式
        emit('mode_set', {'mode': mode, 'message': f'已切换到{get_mode_name(mode)}模式'})
    
    @socketio.on('message')
    def handle_message(data):
        """处理用户消息"""
        session_id = data.get('session_id')
        user_message = data.get('message', '').strip()
        
        if not user_message:
            emit('error', {'message': '消息不能为空'})
            return
        
        # 获取当前对话模式
        mode = dialogue_manager.get_mode(session_id)
        
        # 获取对话历史（上下文）
        history = dialogue_manager.get_history(session_id)
        
        # 获取格式化的上下文（用于大模型）
        context = dialogue_manager.get_context(session_id, max_turns=Config.MAX_CONTEXT_LENGTH)
        
        # 使用NLP处理器生成回复
        try:
            response_data = nlp_processor.process_message(
                user_message, 
                mode=mode,
                history=context,  # 传入格式化的上下文
                session_id=session_id
            )
            
            # 保存对话历史
            dialogue_manager.add_message(session_id, 'user', user_message)
            dialogue_manager.add_message(session_id, 'bot', response_data['response'])
            
            # 发送回复
            emit('response', response_data)
            
        except Exception as e:
            print(f'处理消息时出错: {str(e)}')
            emit('error', {'message': '处理消息时出错，请稍后重试'})
    
    @socketio.on('get_history')
    def handle_get_history(data):
        """获取对话历史"""
        session_id = data.get('session_id')
        history = dialogue_manager.get_history(session_id)
        emit('history', {'history': history})  # 将历史推送给客户端
    
    @socketio.on('clear_history')
    def handle_clear_history(data):
        """清空对话历史"""
        session_id = data.get('session_id')
        dialogue_manager.clear_history(session_id)
        emit('history_cleared', {'message': '历史记录已清空'})

def get_mode_name(mode):
    """获取模式中文名称"""
    mode_names = {
        'chat': '闲聊对话',
        'qa': '知识问答',
        'service': '客服咨询'
    }
    return mode_names.get(mode, '未知模式')  # 提供友好提示

