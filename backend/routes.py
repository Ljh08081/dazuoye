"""
API路由 - B: 后端开发
"""
from flask import Blueprint, request, jsonify  # Flask工具
from backend.dialogue_manager import DialogueManager  # 会话管理
from backend.knowledge_base import KnowledgeBase  # FAQ知识库
import json  # JSON处理

api_bp = Blueprint('api', __name__)  # 创建API蓝图
dialogue_manager = DialogueManager()  # 全局对话管理器
knowledge_base = KnowledgeBase()  # 全局知识库实例

@api_bp.route('/health', methods=['GET'])
def health():
    """健康检查"""
    return jsonify({'status': 'ok'})  # 返回服务状态

@api_bp.route('/modes', methods=['GET'])
def get_modes():
    """获取对话模式列表"""
    return jsonify({
        'modes': [
            {'id': 'chat', 'name': '闲聊对话'},
            {'id': 'qa', 'name': '知识问答'},
            {'id': 'service', 'name': '客服咨询'}
        ]
    })  # 返回前端下拉列表使用的数据

@api_bp.route('/sessions', methods=['GET'])
def get_sessions():
    """获取所有历史会话列表"""
    try:
        sessions = dialogue_manager.get_all_sessions()  # 汇总会话元数据
        return jsonify({'sessions': sessions})
    except Exception as e:
        print(f'获取会话列表失败: {str(e)}')
        return jsonify({'sessions': [], 'error': str(e)}), 500  # 返回错误信息

@api_bp.route('/history/<session_id>', methods=['GET'])
def get_history(session_id):
    """获取对话历史"""
    try:
        history = dialogue_manager.get_history(session_id)  # 拉取指定会话的消息
        # 确保返回的数据格式正确
        if history is None:
            history = []  # 统一为空数组
        return jsonify({
            'history': history,
            'session_id': session_id,
            'count': len(history)
        })
    except Exception as e:
        print(f'获取历史记录失败: {str(e)}')
        return jsonify({'history': [], 'error': str(e)}), 500

@api_bp.route('/history/<session_id>', methods=['DELETE'])
def clear_history(session_id):
    """清空对话历史"""
    dialogue_manager.clear_history(session_id)  # 清空指定会话
    return jsonify({'status': 'success'})

@api_bp.route('/knowledge/faq', methods=['GET'])
def get_faq():
    """获取FAQ列表"""
    faqs = knowledge_base.get_all_faqs_with_ids()  # 带ID返回
    return jsonify({'faqs': faqs})

@api_bp.route('/knowledge/faq', methods=['POST'])
def add_faq():
    """添加FAQ"""
    data = request.json  # 解析JSON体
    question = data.get('question')
    answer = data.get('answer')
    category = data.get('category', 'general')
    
    if not question or not answer:
        return jsonify({'error': '问题或答案不能为空'}), 400  # 参数校验
    
    faq_id = knowledge_base.add_faq(question, answer, category)  # 写入知识库
    return jsonify({'id': faq_id, 'status': 'success'})

@api_bp.route('/knowledge/faq/<faq_id>', methods=['DELETE'])
def delete_faq(faq_id):
    """删除FAQ"""
    success = knowledge_base.delete_faq(faq_id)  # 根据ID删除
    if success:
        return jsonify({'status': 'success'})
    return jsonify({'error': 'FAQ不存在'}), 404  # 未找到

@api_bp.route('/knowledge/import', methods=['POST'])
def import_faqs():
    """批量导入FAQ"""
    try:
        data = request.json  # 读取上传的JSON
        if not data:
            return jsonify({'error': '请求数据为空', 'imported': 0}), 400
        
        faqs = data.get('faqs', [])
        
        if not faqs:
            return jsonify({'error': 'FAQ列表为空', 'imported': 0}), 400
        
        imported = 0
        errors = []
        
        for i, faq in enumerate(faqs):
            try:
                if not isinstance(faq, dict):
                    errors.append(f'第{i+1}条: 格式错误，应为对象')
                    continue  # 跳过非法条目
                
                question = faq.get('question', '').strip()
                answer = faq.get('answer', '').strip()
                
                if not question:
                    errors.append(f'第{i+1}条: 问题不能为空')
                    continue
                
                if not answer:
                    errors.append(f'第{i+1}条: 答案不能为空')
                    continue
                
                knowledge_base.add_faq(
                    question,
                    answer,
                    faq.get('category', 'general')
                )
                imported += 1  # 记录成功数量
            except Exception as e:
                errors.append(f'第{i+1}条: {str(e)}')
        
        result = {
            'imported': imported,
            'total': len(faqs),
            'status': 'success'
        }
        
        if errors:
            result['errors'] = errors[:5]  # 只返回前5个错误
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': f'导入失败: {str(e)}', 'imported': 0}), 500

