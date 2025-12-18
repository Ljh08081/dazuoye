"""
知识库管理 - C: NLP工程
知识库、FAQ管理
"""
import json  # JSON数据持久化
import os  # 文件系统操作
from config import Config  # 路径配置
import jieba  # 中文分词
import re  # 预留的正则工具

class KnowledgeBase:
    """知识库管理器"""
    
    def __init__(self):
        self.faq_file = Config.FAQ_PATH  # FAQ存储路径
        self.faqs = {}  # 内存中的FAQ字典
        self.load_faqs()  # 尝试加载本地数据
        self._init_jieba()  # 初始化分词词典
    
    def _init_jieba(self):
        """初始化jieba分词"""
        # 加载自定义词典（可以从FAQ中提取关键词）
        for faq in self.faqs.values():
            jieba.add_word(faq['question'])  # 将问题加入词典提高匹配度
    
    def load_faqs(self):
        """加载FAQ"""
        if os.path.exists(self.faq_file):
            try:
                with open(self.faq_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.faqs = data  # 加载现有FAQ
            except Exception as e:
                print(f'加载FAQ失败: {str(e)}')
                self.faqs = {}
        else:
            self.faqs = {}  # 未找到文件则初始化
            self._init_default_faqs()
    
    def _init_default_faqs(self):
        """初始化默认FAQ"""
        default_faqs = {
            '1': {
                'question': '你好',
                'answer': '您好！我是智能对话机器人，很高兴为您服务。',
                'category': 'greeting'
            },
            '2': {
                'question': '你是谁',
                'answer': '我是一个智能对话机器人，可以帮助您解答问题、提供客服咨询或进行闲聊对话。',
                'category': 'general'
            },
            '3': {
                'question': '你能做什么',
                'answer': '我可以：1. 回答常见问题 2. 提供客服咨询 3. 进行闲聊对话 4. 分析对话情感',
                'category': 'general'
            }
        }
        self.faqs = default_faqs
        self.save_faqs()  # 将默认内容写入文件
    
    def save_faqs(self):
        """保存FAQ到文件"""
        try:
            os.makedirs(os.path.dirname(self.faq_file), exist_ok=True)  # 确保目录存在
            with open(self.faq_file, 'w', encoding='utf-8') as f:
                json.dump(self.faqs, f, ensure_ascii=False, indent=2)  # 格式化写入
        except Exception as e:
            print(f'保存FAQ失败: {str(e)}')
    
    def add_faq(self, question, answer, category='general'):
        """添加FAQ"""
        # 检查是否已存在相同问题
        for faq_id, faq in self.faqs.items():
            if faq.get('question') == question:
                # 更新现有FAQ
                self.faqs[faq_id]['answer'] = answer
                self.faqs[faq_id]['category'] = category
                self.save_faqs()
                return faq_id
        
        # 添加新FAQ
        if not self.faqs:
            faq_id = '1'
        else:
            try:
                faq_id = str(max([int(k) for k in self.faqs.keys() if k.isdigit()] + [0]) + 1)
            except:
                faq_id = str(len(self.faqs) + 1)
        
        self.faqs[faq_id] = {
            'question': question,
            'answer': answer,
            'category': category
        }
        jieba.add_word(question)  # 新问题加入分词词典
        self.save_faqs()
        return faq_id
    
    def delete_faq(self, faq_id):
        """删除FAQ"""
        if faq_id in self.faqs:
            del self.faqs[faq_id]
            self.save_faqs()
            return True
        return False
    
    def get_all_faqs(self):
        """获取所有FAQ"""
        return list(self.faqs.values())
    
    def get_all_faqs_with_ids(self):
        """获取所有FAQ（包含ID）"""
        return [{'id': faq_id, **faq} for faq_id, faq in self.faqs.items()]
    
    def search(self, query, top_k=3):
        """搜索最相关的FAQ"""
        if not query:
            return []
        
        # 使用简单的关键词匹配和相似度计算
        query_words = set(jieba.cut(query.lower()))
        scores = []
        
        for faq_id, faq in self.faqs.items():
            question = faq['question'].lower()
            question_words = set(jieba.cut(question))
            
            # 计算Jaccard相似度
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

