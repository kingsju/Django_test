# Django_test — Django 学习项目

## 环境

- Python 3.14 + Django 6.0
- 包管理：`uv`（所有命令用 `uv run` 执行）
- 数据库：SQLite（开发阶段）

## 常用命令

```bash
uv run python manage.py runserver      # 启动开发服务器 (http://localhost:8000)
uv run python manage.py migrate        # 执行数据库迁移
uv run python manage.py makemigrations # 生成迁移文件
uv run python manage.py createsuperuser # 创建管理员
uv run python manage.py shell          # Django 交互式 shell
uv run python manage.py startapp <name> # 新建 app
uv add <package>                       # 添加依赖
```

## 项目结构

```
Django_test/
├── manage.py           # Django CLI 入口
├── config/             # 项目配置（settings / urls / wsgi / asgi）
│   ├── settings.py
│   ├── urls.py
│   └── ...
├── pyproject.toml      # uv 项目定义
└── uv.lock             # 锁定的依赖版本
```

## 架构约定

- 用户创建的 app 放在项目根目录下（如 `polls/`, `blog/`）
- 模板使用 Django 默认模板引擎
- 静态文件用每个 app 下的 `static/` 目录