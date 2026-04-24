#!/usr/bin/env python
"""Django 命令行管理工具，所有 manage.py 命令的入口"""
import os
import sys


def main():
    """运行 Django 管理命令"""
    # 设置 Django 使用的配置文件，django-admin 靠这个环境变量找 settings
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        # 如果找不到 Django，说明没安装或虚拟环境没激活
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    # 把命令行参数传给 Django 的命令执行器
    # 例如 python manage.py runserver → execute(['manage.py', 'runserver'])
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
