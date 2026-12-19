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

## 数据库设计

项目采用 SQLite 数据库，通过 Django ORM 实现数据管理。

### BlogPost 博客文章模型

| 字段       | 类型          | 说明     |
| ---------- | ------------- | -------- |
| id         | BigAutoField  | 文章主键 |
| title      | CharField     | 文章标题 |
| text       | TextField     | 文章正文 |
| date_added | DateTimeField | 发布时间 |
| owner      | ForeignKey    | 文章作者 |

用户与博客文章之间为一对多关系，每篇文章均关联一个用户。

## 后台管理与示例数据初始化

本项目使用 Django Admin 实现博客文章管理。

### 1. 创建超级用户

完成数据库迁移后，执行以下命令：

```powershell
python manage.py createsuperuser
```

按照提示设置用户名和密码。

### 2. 启动开发服务器

```powershell
python manage.py runserver
```

### 3. 登录管理后台

访问 http://127.0.0.1:8000/admin/

使用自行创建的超级用户账号登录。

### 4. 添加示例文章

进入博客文章管理模块，添加以下两篇示例文章。

| 标题                | 正文内容                       |
| ------------------- | ------------------------------ |
| 我的第一篇博客      | 简要介绍博客项目及开发经历     |
| Django 开发学习记录 | 介绍 Django ORM 和后台管理功能 |

文章作者由系统自动关联当前登录用户，
发布时间由系统自动生成。

### 5. 后台管理功能

- 博客文章新增与编辑
- 文章标题及正文关键词搜索
- 发布时间与作者筛选
- 自动关联文章作者
- 文章编辑权限校验

## 博客首页

网站首页采用 Django MTV 开发模式，通过 ORM 查询博客文章，
使用 Django 模板进行动态渲染。

访问地址：http://127.0.0.1:8000/

### 主要功能

- 所有用户均可公开浏览博客文章
- 按发布时间升序展示全部文章
- 显示文章标题、正文、作者及发布时间
- 动态统计文章数量
- 无文章时显示友好提示
- 根据用户身份展示管理后台入口
- 支持不同屏幕宽度下的页面布局

### 页面文件结构

| 文件                             | 功能                   |
| -------------------------------- | ---------------------- |
| Blog/urls.py                     | 项目总路由             |
| blogs/urls.py                    | 博客应用路由           |
| blogs/views.py                   | 首页数据查询与页面渲染 |
| blogs/templates/blogs/base.html  | 网站基础模板           |
| blogs/templates/blogs/index.html | 首页文章展示模板       |
| blogs/static/blogs/style.css     | 页面样式               |

## 前台发布与编辑

1. 在 `/accounts/register/` 注册普通用户，或使用已有账号从 `/accounts/login/` 登录。
2. 点击“发布文章”进入 `/new_post/`，填写标题和正文。保存后返回首页。
3. 点击自己的文章旁的“编辑”进入 `/edit_post/<文章编号>/`。修改后保存，作者和发布时间保持不变。
4. 游客可阅读全部文章。其他用户访问或提交他人的编辑页会收到 404。

## 前台用户认证

- 注册成功后自动登录并返回首页。普通用户可以发布文章及编辑本人的文章。
- 游客访问发布或编辑页面时跳转至前台登录页，成功登录后优先返回原页面。
- 点击导航中的“退出登录”提交 POST 请求，退出后返回公开首页。
- 在两个独立的浏览器会话中分别注册两个账号，可以验证互相阅读和仅作者编辑的规则。
- 普通用户无需访问后台。管理员仍可使用 `/admin/` 管理示例数据。

## 自动化测试

执行以下命令运行测试：

```powershell
python manage.py test blogs accounts
```

当前测试覆盖文章创建、数据存储、作者关联、发布时间记录、
游客公开访问、文章时间排序、空数据处理，以及前台发布、编辑、表单校验、作者权限、注册、登录跳转、退出与 CSRF 防护。

## 开发进度

- [x] 开发环境配置
- [x] Django 项目初始化
- [x] 数据库模型设计
- [x] 后台管理与示例数据初始化
- [x] 博客首页展示
- [x] 文章新增与编辑
- [x] 用户注册、登录与退出
- [ ] 用户权限管理
- [ ] 功能测试
