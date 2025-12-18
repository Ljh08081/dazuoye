"""
DeepSeek集成测试脚本
用于测试DeepSeek API连接和功能
"""
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

def test_deepseek_connection():
    """测试DeepSeek API连接"""
    print("=" * 50)
    print("DeepSeek API 连接测试")
    print("=" * 50)
    
    # 检查环境变量
    api_key = os.environ.get('DEEPSEEK_API_KEY', '')
    use_deepseek = os.environ.get('USE_DEEPSEEK', 'true').lower() == 'true'
    
    print(f"\n1. 环境变量检查:")
    print(f"   DEEPSEEK_API_KEY: {'已设置' if api_key else '未设置'}")
    print(f"   USE_DEEPSEEK: {use_deepseek}")
    
    if not api_key:
        print("\n❌ 错误: 未设置 DEEPSEEK_API_KEY")
        print("   请在 .env 文件中设置 DEEPSEEK_API_KEY")
        return False
    
    if not use_deepseek:
        print("\n⚠️  警告: USE_DEEPSEEK 设置为 false")
        print("   请在 .env 文件中设置 USE_DEEPSEEK=true")
        return False
    
    # 测试导入
    try:
        from backend.llm_client import DeepSeekClient
        from backend.prompt_manager import PromptManager
        print("\n2. 模块导入: ✅ 成功")
    except Exception as e:
        print(f"\n2. 模块导入: ❌ 失败 - {str(e)}")
        return False
    
    # 测试客户端初始化
    try:
        client = DeepSeekClient()
        print(f"3. 客户端初始化: ✅ 成功")
        print(f"   模型: {client.model}")
        print(f"   API可用: {client.is_available()}")
    except Exception as e:
        print(f"3. 客户端初始化: ❌ 失败 - {str(e)}")
        return False
    
    if not client.is_available():
        print("\n❌ 错误: DeepSeek客户端不可用")
        return False
    
    # 测试API调用
    print("\n4. API调用测试:")
    try:
        messages = [
            {"role": "system", "content": "你是一个友好的AI助手。"},
            {"role": "user", "content": "你好，请简单介绍一下你自己"}
        ]
        
        print("   正在调用API...")
        response = client.chat(messages, temperature=0.7)
        
        if response:
            print(f"   ✅ API调用成功")
            print(f"   回复: {response[:100]}...")
            return True
        else:
            print(f"   ❌ API调用失败: 返回None")
            return False
            
    except Exception as e:
        print(f"   ❌ API调用失败: {str(e)}")
        return False

def test_prompt_manager():
    """测试Prompt管理器"""
    print("\n" + "=" * 50)
    print("Prompt管理器测试")
    print("=" * 50)
    
    try:
        from backend.prompt_manager import PromptManager
        
        # 测试不同模式的Prompt构建
        modes = ['chat', 'qa', 'service']
        
        for mode in modes:
            print(f"\n{mode.upper()} 模式:")
            messages = PromptManager.build_messages(
                mode=mode,
                user_message="测试消息",
                context=None
            )
            print(f"   消息数量: {len(messages)}")
            print(f"   系统提示词长度: {len(messages[0]['content'])} 字符")
            print(f"   ✅ {mode} 模式Prompt构建成功")
        
        # 测试知识库信息格式化
        faq_results = [
            {"question": "测试问题1", "answer": "测试答案1"},
            {"question": "测试问题2", "answer": "测试答案2"}
        ]
        kb_info = PromptManager.format_knowledge_base_info(faq_results)
        print(f"\n知识库信息格式化:")
        print(f"   长度: {len(kb_info)} 字符")
        print(f"   ✅ 格式化成功")
        
        return True
        
    except Exception as e:
        print(f"❌ Prompt管理器测试失败: {str(e)}")
        return False

def test_nlp_processor():
    """测试NLP处理器"""
    print("\n" + "=" * 50)
    print("NLP处理器测试")
    print("=" * 50)
    
    try:
        from backend.nlp_processor import NLPProcessor
        
        processor = NLPProcessor()
        print("✅ NLP处理器初始化成功")
        
        # 测试不同模式
        test_cases = [
            ("chat", "你好，今天天气不错"),
            ("qa", "什么是人工智能"),
            ("service", "如何退款")
        ]
        
        for mode, message in test_cases:
            print(f"\n测试 {mode} 模式:")
            print(f"   输入: {message}")
            
            try:
                result = processor.process_message(
                    message=message,
                    mode=mode,
                    history=None,
                    session_id="test_session"
                )
                
                print(f"   回复: {result['response'][:50]}...")
                print(f"   使用大模型: {result.get('used_llm', False)}")
                print(f"   ✅ {mode} 模式处理成功")
            except Exception as e:
                print(f"   ❌ {mode} 模式处理失败: {str(e)}")
        
        return True
        
    except Exception as e:
        print(f"❌ NLP处理器测试失败: {str(e)}")
        return False

if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("DeepSeek集成完整测试")
    print("=" * 50)
    
    results = []
    
    # 测试1: API连接
    results.append(("API连接", test_deepseek_connection()))
    
    # 测试2: Prompt管理器
    results.append(("Prompt管理器", test_prompt_manager()))
    
    # 测试3: NLP处理器
    results.append(("NLP处理器", test_nlp_processor()))
    
    # 总结
    print("\n" + "=" * 50)
    print("测试总结")
    print("=" * 50)
    
    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{name}: {status}")
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n🎉 所有测试通过！DeepSeek集成正常。")
    else:
        print("\n⚠️  部分测试失败，请检查配置和网络连接。")
    
    print("\n提示:")
    print("1. 如果API连接失败，请检查:")
    print("   - .env 文件中的 DEEPSEEK_API_KEY 是否正确")
    print("   - USE_DEEPSEEK 是否设置为 true")
    print("   - 网络连接是否正常")
    print("   - API密钥是否有效且有余额")
    print("\n2. 如果测试通过，可以运行 python app.py 启动完整系统")

