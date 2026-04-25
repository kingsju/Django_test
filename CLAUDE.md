# Django_test — Django 学习项目

## 环境

- Python 3.14.3 + Django 6.0.4
- 包管理：`uv`（所有 Python 命令用 `uv run` 前缀执行）
- 虚拟环境：`.venv/`（uv 自动管理）
- 数据库：SQLite（`db.sqlite3`）
- 代码注释：全部中文

## 常用命令

```bash
# 开发
./run.sh                                  # 一键启动开发服务器
uv run python manage.py runserver         # 启动开发服务器 (http://localhost:8000)
uv run python manage.py shell             # Django 交互式 shell，可测试 ORM

# 数据库
uv run python manage.py makemigrations    # 生成迁移文件（model 改了就要跑）
uv run python manage.py migrate           # 执行迁移（把改动同步到数据库）
uv run python manage.py dbshell           # 直接连接数据库命令行

# App 管理
uv run python manage.py startapp <name>   # 创建新 app
uv run python manage.py createsuperuser   # 创建管理员账号

# 依赖
uv add <package>                          # 添加依赖
uv sync                                   # 同步依赖（别人改了 pyproject.toml 后执行）
```

## 项目结构

```
Django_test/
├── manage.py           # Django 命令行入口（所有操作的起点）
├── run.sh              # 一键启动脚本
├── config/             # 项目配置中心
│   ├── settings.py     # 全局配置（数据库、中间件、INSTALLED_APPS...）
│   ├── urls.py         # 根 URL 路由表
│   ├── wsgi.py         # 同步部署入口（Gunicorn）
│   └── asgi.py         # 异步部署入口（Uvicorn/Daphne）
├── teaching/           # Django 教学大纲 + 各课内容
├── pyproject.toml      # uv 项目定义 & 依赖声明
├── uv.lock             # 锁定的依赖版本
└── .vscode/            # VSCode 配置
    ├── launch.json     # 调试启动配置（F5 即可调试 Django）
    └── settings.json   # Python 解释器路径
```

## VSCode 调试

- 按 `F5` 或点「运行和调试」→ 选 **「Django: 启动开发服务器」**
- 在代码里点行号左侧打红点（断点），请求进来自动停住
- 调试面板可查看变量、调用栈、单步执行

## 架构约定

- 用户创建的 app 放在项目根目录下（如 `polls/`, `blog/`）
- app 创建后记得在 `config/settings.py` 的 `INSTALLED_APPS` 中注册
- 模板文件用每个 app 下的 `templates/<app名>/` 目录
- 静态文件用每个 app 下的 `static/<app名>/` 目录
- 所有代码注释必须用中文
- 每次修改代码后必须 git commit

## 学习路径

按 `teaching/` 目录下的教学大纲逐步学习：

1. 项目框架 → 2. Model 层 → 3. Admin → 4. View → 5. URL → 6. Template → ...
