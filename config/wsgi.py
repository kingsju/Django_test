"""
WSGI 配置（Web 服务器网关接口）

暴露一个名为 application 的 WSGI 可调用对象，同步服务器（如 Gunicorn、uWSGI）
通过这个入口来运行 Django。

WSGI 是 Python Web 应用和 Web 服务器之间的标准接口，
每次 HTTP 请求都会调用这个 application 对象。

更多信息：
https://docs.djangoproject.com/en/6.0/howto/deployment/wsgi/
"""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

application = get_wsgi_application()
