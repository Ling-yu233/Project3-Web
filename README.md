# Project 3 - Django Blog

## 项目简介

Python 程序设计课程项目三：Web 开发。

使用 Django 框架开发一个具有用户认证、文章发布、
文章编辑及权限管理功能的博客系统。

## 技术栈

- Python 3.13
- Django 5.2 LTS
- SQLite
- HTML / CSS

## 环境配置

1. 创建 Python 虚拟环境

    python -m venv .venv

2. 激活虚拟环境（Windows PowerShell）

    .\.venv\Scripts\Activate.ps1

3. 安装项目依赖

    python -m pip install -r requirements.txt

4. 生成本地 Django 密钥（首次运行时执行）

```powershell
python -c "from django.core.management.utils import get_random_secret_key; open('.django-secret-key', 'x', encoding='utf-8').write(get_random_secret_key())"
```

5. 初始化数据库

```powershell
python manage.py migrate
```

6. 启动开发服务器

```powershell
python manage.py runserver
```

7. 访问网站

http://127.0.0.1:8000/

## 开发进度

- [x] 开发环境配置
- [x] Django 项目初始化
- [ ] 数据库模型设计
- [ ] 博客首页展示
- [ ] 文章新增与编辑
- [ ] 用户注册与登录
- [ ] 用户权限管理
- [ ] 功能测试
