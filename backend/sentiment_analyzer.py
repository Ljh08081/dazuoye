"""
情感分析器 - C: NLP工程
情感分析
"""

from snownlp import SnowNLP  # 中文情感分析库
import jieba  # 分词库（用于关键词匹配）

class SentimentAnalyzer:
    """情感分析器"""
    
    def __init__(self):
        self.positive_words = {
            '好', '棒', '赞', '喜欢', '满意', '开心', '高兴', '不错', '优秀', '完美',
            '感谢', '谢谢', '太好了', '很棒', '非常好', '太好了'
        }  # 简单的积极词典
        self.negative_words = {
            '差', '坏', '糟糕', '讨厌', '不满', '生气', '愤怒', '失望', '垃圾', '烂',
            '投诉', '问题', '错误', '失败', '不好', '太差'
        }  # 简单的消极词典
    
    def analyze(self, text):
        """分析文本情感"""
        if not text:
            return {
                'sentiment': 'neutral',
                'score': 0.5,
                'label': '中性'
            }  # 空文本默认中性
        
        # 使用SnowNLP进行情感分析
        try:
            s = SnowNLP(text)
            snow_score = s.sentiments  # 返回0-1之间的分数
        except:
            snow_score = 0.5  # 失败时默认中性
        
        # 使用关键词增强
        text_lower = text.lower()
        positive_count = sum(1 for word in self.positive_words if word in text_lower)
        negative_count = sum(1 for word in self.negative_words if word in text_lower)
        
        # 综合评分
        if positive_count > negative_count:
            final_score = min(0.9, snow_score + 0.2)  # 积极词多时上调
        elif negative_count > positive_count:
            final_score = max(0.1, snow_score - 0.2)  # 消极词多时下调
        else:
            final_score = snow_score  # 无明显偏差则保持原分
        
        # 确定情感标签
        if final_score >= 0.7:
            sentiment = 'positive'
            label = '积极'
        elif final_score <= 0.3:
            sentiment = 'negative'
            label = '消极'
        else:
            sentiment = 'neutral'
            label = '中性'
        
        return {
            'sentiment': sentiment,
            'score': round(final_score, 3),
            'label': label,
            'snow_score': round(snow_score, 3)
        }
    
    def analyze_batch(self, texts):
        """批量分析情感"""
        return [self.analyze(text) for text in texts]  # 对每条文本逐一分析
