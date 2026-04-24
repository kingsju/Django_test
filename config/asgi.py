"""
ASGI 配置（异步服务器网关接口）

暴露一个名为 application 的 ASGI 可调用对象，异步服务器（如 Uvicorn、Daphne）
通过这个入口来运行 Django。

ASGI 相比 WSGI 支持异步处理、WebSocket、长连接等场景。

更多信息：
https://docs.djangoproject.com/en/6.0/howto/deployment/asgi/
"""

import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

application = get_asgi_application()
