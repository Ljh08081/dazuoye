"""
大模型调用接口 - B: 后端开发
封装大模型调用接口、管理对话上下文、控制什么时候调用大模型
"""
import requests  # HTTP客户端
import json  # JSON处理（备用）
from config import Config  # 配置常量
from typing import List, Dict, Optional  # 类型提示

class DeepSeekClient:
    """DeepSeek API客户端"""
    
    def __init__(self):
        self.api_key = Config.DEEPSEEK_API_KEY  # 密钥
        self.api_url = "https://api.deepseek.com/v1/chat/completions"  # API地址
        self.model = Config.DEEPSEEK_MODEL  # 模型名称
        self.enabled = Config.USE_DEEPSEEK and bool(self.api_key)  # 是否启用
    
    def chat(self, messages: List[Dict[str, str]], temperature: float = 0.7, max_tokens: int = 2000) -> Optional[str]:
        """
        调用DeepSeek API进行对话
        
        Args:
            messages: 消息列表，格式为 [{"role": "user", "content": "..."}, ...]
            temperature: 温度参数，控制回复的随机性
            max_tokens: 最大token数
        
        Returns:
            模型回复内容，如果失败返回None
        """
        if not self.enabled:
            return None  # 未启用则直接返回
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        data = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False  # 当前使用非流式
        }
        
        try:
            response = requests.post(
                self.api_url,
                headers=headers,
                json=data,
                timeout=30  # 设置超时防止长时间阻塞
            )
            response.raise_for_status()  # 非200会抛异常
            
            result = response.json()
            if "choices" in result and len(result["choices"]) > 0:
                return result["choices"][0]["message"]["content"].strip()  # 取第一条回复
            else:
                print(f"DeepSeek API返回异常: {result}")
                return None
                
        except requests.exceptions.HTTPError as e:
            error_msg = str(e)
            if e.response.status_code == 401:
                print(f"DeepSeek API认证失败: API密钥无效")
            elif e.response.status_code == 402:
                print(f"DeepSeek API调用失败: 账户余额不足或需要付费 (402 Payment Required)")
                print(f"请检查: 1. 账户是否有余额 2. API密钥是否正确 3. 是否需要充值")
            elif e.response.status_code == 429:
                print(f"DeepSeek API调用失败: 请求频率过高 (429 Too Many Requests)")
            else:
                print(f"DeepSeek API调用失败: HTTP {e.response.status_code} - {error_msg}")
            return None
        except requests.exceptions.RequestException as e:
            print(f"调用DeepSeek API失败: {str(e)}")
            return None
        except Exception as e:
            print(f"处理DeepSeek API响应失败: {str(e)}")
            return None
    
    def is_available(self) -> bool:
        """检查大模型是否可用"""
        return self.enabled  # 直接返回布尔标记

