#!/bin/bash
# Django 开发服务器一键启动脚本
# 用法: ./run.sh
set -e
cd "$(dirname "$0")"
exec uv run python manage.py runserver
