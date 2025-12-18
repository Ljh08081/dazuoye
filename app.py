"""
主应用入口 - A: 项目负责人
架构设计、模块整合
"""
from flask import Flask  # Flask web framework for HTTP routes and templating
from flask_socketio import SocketIO  # WebSocket support
from flask_cors import CORS  # Cross-Origin Resource Sharing configuration
import os  # File system utilities

from config import Config  # Centralized configuration
from backend.routes import api_bp  # REST API blueprint
from backend.websocket_handler import init_websocket_handlers  # Socket.IO handlers registrar

def create_app():
    """创建Flask应用"""
    app = Flask(__name__, 
                static_folder='frontend/static',  # 指定静态文件目录
                template_folder='frontend/templates')  # 指定模板目录
    app.config.from_object(Config)  # 加载配置对象
    
    # 初始化CORS，允许任意来源访问HTTP与WebSocket接口
    CORS(app, resources={r"/*": {"origins": "*"}})
    
    # 初始化SocketIO，使用threading模式兼容Python 3.13
    socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')
    
    # 注册REST API蓝图，统一挂载到 /api 前缀
    app.register_blueprint(api_bp, url_prefix='/api')
    
    # 初始化WebSocket处理器，注册所有事件监听
    init_websocket_handlers(socketio)
    
    # 确保必要的目录存在，避免文件读写失败
    os.makedirs('data', exist_ok=True)
    os.makedirs('models', exist_ok=True)
    os.makedirs('frontend/static', exist_ok=True)
    os.makedirs('frontend/templates', exist_ok=True)
    
    @app.route('/')
    def index():
        """主页面"""
        from flask import render_template  # 延迟导入避免循环引用
        return render_template('index.html')  # 渲染前端入口页面
    
    return app, socketio  # 返回Flask和SocketIO实例，供外部调用

if __name__ == '__main__':
    app, socketio = create_app()  # 创建应用实例
    # 注意：allow_unsafe_werkzeug=True 仅用于本地开发环境，生产环境请使用专业 WSGI/ASGI 服务器
    socketio.run(app, host='0.0.0.0', port=5000, debug=True, allow_unsafe_werkzeug=True)  # 启动服务器

