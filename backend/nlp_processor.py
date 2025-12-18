"""
NLP处理器 - C: NLP工程
知识库、情感分析、对话模式处理、大模型集成
"""
from backend.knowledge_base import KnowledgeBase  # FAQ检索模块
from backend.sentiment_analyzer import SentimentAnalyzer  # 情感分析
from backend.llm_client import DeepSeekClient  # 大模型客户端
from backend.prompt_manager import PromptManager  # Prompt构造器
import random  # 备用回复随机化
import re  # 预留扩展

class NLPProcessor:
    """NLP处理器，整合知识库、情感分析和大模型"""
    
    def __init__(self):
        self.knowledge_base = KnowledgeBase()  # FAQ管理器
        self.sentiment_analyzer = SentimentAnalyzer()  # 情感分析器
        self.llm_client = DeepSeekClient()  # 大模型客户端
    
    def process_message(self, message, mode='chat', history=None, session_id=None):
        """处理用户消息，生成回复"""
        # 情感分析
        sentiment_result = self.sentiment_analyzer.analyze(message)
        
        # 获取对话上下文（用于大模型）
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
    
    def _format_history_for_llm(self, history):
        """格式化历史记录为大模型格式"""
        if not history:
            return []
        
        formatted = []
        for msg in history:
            role = msg.get('role', 'user')
            content = msg.get('content', '')
            # 将bot角色转换为assistant
            if role == 'bot':
                role = 'assistant'
            formatted.append({'role': role, 'content': content})
        
        return formatted
    
    def _should_use_llm(self, mode, response):
        """判断是否使用了大模型（用于前端显示）"""
        # 如果返回的是默认回复，说明没有使用大模型
        default_responses = [
            '抱歉，我没有找到相关答案',
            '感谢您的咨询',
            '嗯，我在听呢'
        ]
        return not any(default in response for default in default_responses)
    
    def _process_qa(self, message, context=None):
        """处理知识问答模式 - 优先知识库，无答案时使用大模型"""
        # 1. 优先从知识库搜索
        kb_results = self.knowledge_base.search(message, top_k=3)
        
        # 2. 如果知识库有相关答案，使用知识库
        if kb_results and len(kb_results) > 0:
            # 如果相似度较高，直接返回知识库答案
            # 这里可以根据相似度阈值决定是否使用大模型增强
            return kb_results[0]['answer']
        
        # 3. 知识库没有答案，使用大模型
        if self.llm_client.is_available():
            kb_info = PromptManager.format_knowledge_base_info(kb_results)
            messages = PromptManager.build_messages(
                mode='qa',
                user_message=message,
                context=context,
                knowledge_base_info=kb_info
            )
            
            llm_response = self.llm_client.chat(messages, temperature=0.7)
            if llm_response:
                return llm_response
        
        # 4. 大模型不可用，返回默认回复
        return self._get_default_response('qa')
    
    def _process_service(self, message, context=None):
        """处理客服咨询模式 - 优先知识库，无答案时使用大模型"""
        # 1. 关键词匹配常见客服问题（快速响应）
        service_keywords = {
            '退款': '关于退款，请在订单页面申请，我们会在1-3个工作日内处理。',
            '退货': '如需退货，请确保商品未使用且包装完好，联系客服处理。',
            '物流': '您可以在订单详情中查看物流信息，如有问题请联系客服。',
            '投诉': '非常抱歉给您带来不便，请详细描述问题，我们会尽快处理。',
            '账号': '关于账号问题，请提供您的用户名或邮箱，我们会协助处理。',
            '密码': '如需重置密码，请点击登录页面的"忘记密码"链接。',
            '支付': '支付相关问题，请检查支付方式是否正确，或联系支付平台客服。'
        }
        
        message_lower = message.lower()
        for keyword, answer in service_keywords.items():
            if keyword in message_lower:
                return answer
        
        # 2. 从知识库搜索
        kb_results = self.knowledge_base.search(message, top_k=3)
        
        # 3. 如果知识库有相关答案，使用知识库
        if kb_results and len(kb_results) > 0:
            return kb_results[0]['answer']
        
        # 4. 知识库没有答案，使用大模型
        if self.llm_client.is_available():
            kb_info = PromptManager.format_knowledge_base_info(kb_results)
            messages = PromptManager.build_messages(
                mode='service',
                user_message=message,
                context=context,
                knowledge_base_info=kb_info
            )
            
            llm_response = self.llm_client.chat(messages, temperature=0.5)  # 客服模式降低温度，更专业
            if llm_response:
                return llm_response
        
        # 5. 大模型不可用，返回默认回复
        return self._get_default_response('service')
    
    def _process_chat(self, message, context=None):
        """处理闲聊对话模式 - 直接使用大模型"""
        # 闲聊模式直接使用大模型，提供更自然的对话体验
        
        # 1. 如果大模型可用，优先使用大模型
        if self.llm_client.is_available():
            messages = PromptManager.build_messages(
                mode='chat',
                user_message=message,
                context=context
            )
            
            llm_response = self.llm_client.chat(messages, temperature=0.8)  # 闲聊模式提高温度，更灵活
            if llm_response:
                return llm_response
            else:
                # API调用失败，返回提示信息
                return "抱歉，大模型服务暂时不可用。可能是API密钥无效或账户余额不足，请检查配置。\n\n" + self._get_fallback_response(message)
        
        # 2. 大模型不可用时的备用回复
        return self._get_fallback_response(message)
    
    def _get_fallback_response(self, message):
        """获取备用回复"""
        # 问候语处理
        greetings = {
            '你好', '您好', 'hello', 'hi', '早上好', '下午好', '晚上好'
        }
        if any(greeting in message for greeting in greetings):
            responses = [
                '你好！很高兴和你聊天！',
                '您好！有什么可以帮您的吗？',
                '嗨！今天过得怎么样？'
            ]
            return random.choice(responses)
        
        # 询问身份
        if any(word in message for word in ['你是谁', '你是什么', '介绍一下']):
            return '我是一个智能对话机器人，可以和你聊天、回答问题，还能分析对话的情感呢！'
        
        # 询问能力
        if any(word in message for word in ['你能', '你会', '功能', '做什么']):
            return '我可以和你聊天、回答知识问题、提供客服咨询，还能分析对话的情感。你想试试哪个功能？'
        
        # 默认回复
        return self._get_default_response('chat')
    
    def _get_default_response(self, mode):
        """获取默认回复"""
        default_responses = {
            'qa': '抱歉，我没有找到相关答案。您可以尝试换个问法，或者切换到其他模式。',
            'service': '感谢您的咨询。如需帮助，请详细描述您的问题，我会尽力协助您。',
            'chat': '嗯，我在听呢。能详细说说吗？或者我们可以聊聊其他话题。'
        }
        return default_responses.get(mode, '我理解了，还有其他问题吗？')

