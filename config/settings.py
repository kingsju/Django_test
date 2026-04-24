"""
Django 项目配置文件

由 'django-admin startproject' 自动生成，Django 6.0.4

更多配置项说明：
https://docs.djangoproject.com/en/6.0/topics/settings/
https://docs.djangoproject.com/en/6.0/ref/settings/
"""

from pathlib import Path

# 项目根目录路径
# BASE_DIR / 'subdir' 这种写法是 Python pathlib 提供的路径拼接方式
BASE_DIR = Path(__file__).resolve().parent.parent


# ============================================================
# 快速启动配置 —— 仅用于开发，生产环境需修改
# https://docs.djangoproject.com/en/6.0/howto/deployment/checklist/
# ============================================================

# !!! 安全警告：生产环境中必须保密 SECRET_KEY，从环境变量读取
# 这个密钥用于：CSRF token 签名、Session 加密、密码重置 token 等
SECRET_KEY = 'django-insecure-0avtm1+5**8%y%34ajgw$6$3f=&e=mo##-%_pet9u0tlflnf2c'

# !!! 安全警告：生产环境绝对不能开启 DEBUG
# DEBUG=True 时 Django 会在出错页面显示代码、变量值等敏感信息
DEBUG = True

# 允许访问的域名/IP 列表
# DEBUG=True 且列表为空时，自动允许 localhost 和 127.0.0.1
# 生产环境必须填写实际域名，如 ['example.com', 'www.example.com']
ALLOWED_HOSTS = []


# ============================================================
# 应用注册 —— 所有 app（包括内置和自定义）必须在这里注册才能生效
# ============================================================

INSTALLED_APPS = [
    'django.contrib.admin',          # 管理后台
    'django.contrib.auth',           # 用户认证系统（登录/注册/权限）
    'django.contrib.contenttypes',   # 内容类型框架（Admin 依赖此项）
    'django.contrib.sessions',       # Session 会话管理
    'django.contrib.messages',       # 消息通知框架
    'django.contrib.staticfiles',    # 静态文件管理（CSS/JS/图片）
    # 以后自己创建的 app 加在下面，格式：'app名称.apps.XxxConfig'
]

# ============================================================
# 中间件 —— 请求/响应处理链，按顺序执行
# 请求阶段：从上到下依次处理
# 响应阶段：从下到上反向处理（洋葱模型）
# ============================================================

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',            # 安全相关响应头（XSS/clickjacking 防护）
    'django.contrib.sessions.middleware.SessionMiddleware',     # Session 支持（读写 request.session）
    'django.middleware.common.CommonMiddleware',                # URL 尾部斜杠规范化、禁止特定 User-Agent
    'django.middleware.csrf.CsrfViewMiddleware',                # CSRF 跨站请求伪造防护
    'django.contrib.auth.middleware.AuthenticationMiddleware',  # 用户认证（设置 request.user）
    'django.contrib.messages.middleware.MessageMiddleware',     # 一次性消息（redirect 后显示提示）
    'django.middleware.clickjacking.XFrameOptionsMiddleware',   # 防止页面被嵌入 iframe
]

# 根 URL 配置文件路径
# Django 收到请求后从这里开始匹配 URL
ROOT_URLCONF = 'config.urls'

# ============================================================
# 模板引擎配置
# ============================================================

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',  # 使用 Django 自带模板引擎
        'DIRS': [],               # 全局模板目录，通常设为 [BASE_DIR / 'templates']
        'APP_DIRS': True,         # True = 自动在每个 app 下的 templates/ 目录查找模板
        'OPTIONS': {
            'context_processors': [  # 模板上下文处理器：渲染每个模板时自动注入的变量
                'django.template.context_processors.request',           # 模板中可直接使用 request 对象
                'django.contrib.auth.context_processors.auth',          # 模板中可直接使用 user 和 perms
                'django.contrib.messages.context_processors.messages',  # 模板中可直接使用 messages
            ],
        },
    },
]

# WSGI 应用入口（同步服务器用，如 Gunicorn）
WSGI_APPLICATION = 'config.wsgi.application'


# ============================================================
# 数据库配置
# https://docs.djangoproject.com/en/6.0/ref/settings/#databases
# ============================================================

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',   # 数据库引擎，SQLite 最简单无需安装
        'NAME': BASE_DIR / 'db.sqlite3',           # 数据库文件路径
        # MySQL 示例：
        # 'ENGINE': 'django.db.backends.mysql',
        # 'NAME': 'mydb',
        # 'USER': 'root',
        # 'PASSWORD': 'password',
        # 'HOST': 'localhost',
        # 'PORT': '3306',
        # PostgreSQL 示例：
        # 'ENGINE': 'django.db.backends.postgresql',
    }
}


# ============================================================
# 密码验证规则
# https://docs.djangoproject.com/en/6.0/ref/settings/#auth-password-validators
# ============================================================

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},  # 密码不能和用户名太像
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},             # 密码最小长度
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},            # 不能用常见密码（如 123456）
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},           # 不能纯数字
]


# ============================================================
# 国际化配置
# https://docs.djangoproject.com/en/6.0/topics/i18n/
# ============================================================

LANGUAGE_CODE = 'en-us'       # 语言代码，中文用 'zh-hans'
TIME_ZONE = 'UTC'             # 时区，中国用 'Asia/Shanghai'
USE_I18N = True               # 是否启用多语言翻译
USE_TZ = True                 # 是否使用时区感知的时间（建议保持 True）


# ============================================================
# 静态文件配置（CSS、JavaScript、图片等）
# https://docs.djangoproject.com/en/6.0/howto/static-files/
# ============================================================

STATIC_URL = 'static/'        # 静态文件的 URL 前缀，如 /static/style.css

# 生产环境统一收集静态文件的目录（开发阶段不需要）
# STATIC_ROOT = BASE_DIR / 'staticfiles'

# 默认主键字段类型
# Django 3.2+ 默认用 BigAutoField（64 位整数自增），替代原来的 AutoField（32 位）
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
