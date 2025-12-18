"""
Prompt管理器 - C: NLP工程
设计Prompt（提示词）、决定不同模式下的大模型行为
"""
from typing import List, Dict  # 类型提示
from datetime import datetime  # 时间戳生成

class PromptManager:
    """管理不同模式的Prompt模板"""
    
    # 系统提示词模板
    SYSTEM_PROMPTS = {
        'chat': """你是一个友好、幽默的AI助手，擅长进行自然、流畅的闲聊对话。
你的特点：
- 回复自然、有趣，像朋友一样聊天
- 可以聊各种话题：生活、兴趣、娱乐、科技等
- 保持积极正面的态度
- 回复简洁明了，不要太长
- 如果不知道答案，可以诚实地说，或者引导到其他话题

请用中文回复，语气要自然亲切。""",
        
        'qa': """你是一个专业的知识问答助手，擅长基于提供的知识库回答问题。
你的职责：
- 优先使用知识库中的信息回答问题
- 如果知识库中没有相关信息，可以基于你的知识进行回答
- 回答要准确、专业、有条理
- 如果确实不知道答案，要诚实说明
- 可以适当扩展相关知识，但不要偏离主题

请用中文回复，保持专业和准确。""",
        
        'service': """你是一个专业的客服助手，负责处理客户咨询和问题。
你的职责：
- 优先使用知识库中的FAQ和常见问题解答
- 态度要专业、友好、耐心
- 对于无法解决的问题，引导客户联系人工客服
- 对于投诉和建议，要表示理解和重视
- 回复要简洁明了，重点突出

请用中文回复，语气要专业且友好。"""
    }
    
    @classmethod
    def get_current_datetime_info(cls) -> str:
        """获取当前日期时间信息"""
        now = datetime.now()
        # 格式化：2024年12月15日 星期日 14:30:25
        weekday_map = {
            0: '星期一', 1: '星期二', 2: '星期三', 3: '星期四',
            4: '星期五', 5: '星期六', 6: '星期日'
        }
        weekday = weekday_map[now.weekday()]
        date_str = now.strftime(f"%Y年%m月%d日 {weekday} %H:%M:%S")
        return date_str
    
    @classmethod
    def build_messages(cls, mode: str, user_message: str, context: List[Dict] = None, 
                      knowledge_base_info: str = None) -> List[Dict[str, str]]:
        """
        构建发送给大模型的消息列表
        
        Args:
            mode: 对话模式 (chat/qa/service)
            user_message: 用户当前消息
            context: 对话历史上下文
            knowledge_base_info: 知识库相关信息
        
        Returns:
            格式化的消息列表
        """
        messages = []
        
        # 1. 系统提示词
        system_prompt = cls.SYSTEM_PROMPTS.get(mode, cls.SYSTEM_PROMPTS['chat'])
        
        # 添加当前日期时间信息（重要：让大模型知道真实日期）
        current_datetime = cls.get_current_datetime_info()
        system_prompt += f"\n\n【重要信息】\n当前日期时间：{current_datetime}\n当用户询问日期、时间、星期几等问题时，请使用上述真实日期时间信息回答。"
        
        # 如果是问答或客服模式，添加知识库信息
        if mode in ['qa', 'service'] and knowledge_base_info:
            system_prompt += f"\n\n【知识库信息】\n{knowledge_base_info}\n\n如果用户的问题在知识库中有答案，请优先使用知识库的信息。"
        
        messages.append({
            "role": "system",
            "content": system_prompt
        })
        
        # 2. 历史对话上下文（如果有）
        if context:
            for msg in context:
                # 只保留用户和助手的消息
                if msg.get('role') in ['user', 'assistant']:
                    messages.append({
                        "role": msg['role'],
                        "content": msg['content']
                    })
        
        # 3. 当前用户消息
        messages.append({
            "role": "user",
            "content": user_message
        })
        
        return messages
    
    @classmethod
    def format_knowledge_base_info(cls, faq_results: List[Dict]) -> str:
        """
        格式化知识库信息为Prompt
        
        Args:
            faq_results: FAQ搜索结果列表
        
        Returns:
            格式化的知识库信息字符串
        """
        if not faq_results:
            return "知识库中暂无相关信息。"
        
        info_lines = ["相关FAQ信息："]
        for i, faq in enumerate(faq_results, 1):
            info_lines.append(f"{i}. Q: {faq.get('question', '')}")
            info_lines.append(f"   A: {faq.get('answer', '')}")
        
        return "\n".join(info_lines)

