"""
配置文件 - A: 项目负责人
"""
import os  # 访问环境变量与路径
from dotenv import load_dotenv  # 加载 .env 文件中的配置

load_dotenv()  # 在模块导入时加载环境变量

class Config:
    """应用配置"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'  # Flask安全密钥
    
    # 数据库配置
    DATABASE_PATH = 'data/database.db'  # 预留给关系型/本地数据库
    
    # 知识库配置
    KNOWLEDGE_BASE_PATH = 'data/knowledge_base.json'  # 知识库文件路径
    FAQ_PATH = 'data/faq.json'  # FAQ文件路径
    
    # 对话配置
    MAX_CONTEXT_LENGTH = 10  # 最大上下文轮数
    DEFAULT_MODE = 'chat'  # 默认对话模式: chat/qa/service
    
    # NLP配置
    SENTIMENT_MODEL_PATH = 'models/sentiment'  # 情感分析模型目录
    
    # WebSocket配置
    CORS_ORIGINS = "*"  # 允许的跨域来源
    
    # DeepSeek大模型配置
    DEEPSEEK_API_KEY = os.environ.get('DEEPSEEK_API_KEY', '')  # DeepSeek密钥
    DEEPSEEK_MODEL = os.environ.get('DEEPSEEK_MODEL', 'deepseek-chat')  # 默认模型
    USE_DEEPSEEK = os.environ.get('USE_DEEPSEEK', 'true').lower() == 'true'  # 是否启用DeepSeek
    
    # OpenAI配置（可选，用于增强对话能力）
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY', '')  # OpenAI密钥
    USE_OPENAI = False  # 是否启用OpenAI（当前关闭）

