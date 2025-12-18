"""
快速创建.env文件
用法: python create_env.py <your_api_key>
或直接运行，然后粘贴API密钥
"""
import sys
import os
import secrets

def create_env_file(api_key=None):
    """创建.env文件"""
    
    if api_key:
        # 从命令行参数获取
        api_key = api_key.strip()
    else:
        # 交互式输入
        print("=" * 60)
        print("快速配置 .env 文件")
        print("=" * 60)
        print()
        print("请粘贴你的DeepSeek API密钥（以sk-开头）")
        print("提示: 如果已复制到剪贴板，可以直接粘贴")
        print()
        api_key = input("API密钥: ").strip()
    
    if not api_key:
        print("❌ 错误: API密钥不能为空")
        return False
    
    # 创建.env文件内容
    env_content = f"""# DeepSeek API配置
# 自动生成配置文件
DEEPSEEK_API_KEY={api_key}
DEEPSEEK_MODEL=deepseek-chat
USE_DEEPSEEK=true

# 应用密钥（自动生成）
SECRET_KEY={secrets.token_urlsafe(32)}
"""
    
    try:
        # 检查是否已存在
        if os.path.exists('.env'):
            print("⚠️  已存在 .env 文件")
            overwrite = input("是否覆盖？(y/n): ").strip().lower()
            if overwrite != 'y':
                print("已取消")
                return False
        
        # 写入文件
        with open('.env', 'w', encoding='utf-8') as f:
            f.write(env_content)
        
        print()
        print("✅ 成功创建 .env 文件！")
        print()
        print(f"配置信息:")
        print(f"  - API密钥: {api_key[:10]}...{api_key[-4:]}")
        print(f"  - 模型: deepseek-chat")
        print(f"  - 状态: 已启用")
        print()
        print("下一步:")
        print("  运行测试: python test_deepseek.py")
        print("  启动系统: python app.py")
        print()
        
        return True
        
    except Exception as e:
        print(f"❌ 创建失败: {str(e)}")
        return False

if __name__ == "__main__":
    # 从命令行参数获取API密钥
    if len(sys.argv) > 1:
        api_key = sys.argv[1]
        create_env_file(api_key)
    else:
        # 交互式输入
        try:
            create_env_file()
        except KeyboardInterrupt:
            print("\n\n已取消")

