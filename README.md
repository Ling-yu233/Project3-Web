# 开发手记 · Django 博客

深圳大学《Python 程序设计》项目三，完成练习 19-1 Blog 和 19-5 Protected Blog。首页公开展示每篇文章的全文，按发布时间从早到晚排列。注册用户可以发文，只有作者可以编辑原文。访问他人的编辑链接会返回 404。

## 快速运行

本地验证环境为 Windows、Python 3.13.5、Django 5.2.20、SQLite 3.45.3。依赖版本见 [requirements.txt](requirements.txt)。静态资源随仓库提供，无需另装前端工具或数据库服务。

### 首次安装

在 PowerShell 中执行。如果已有项目副本，直接进入包含 `manage.py` 的目录，从创建虚拟环境开始。下面直接调用虚拟环境里的 Python，无需修改脚本执行策略。

```powershell
git clone https://github.com/Ling-yu233/Project3-Web.git
Set-Location Project3-Web
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

if (-not (Test-Path -LiteralPath .django-secret-key)) {
    .\.venv\Scripts\python.exe -c "from django.core.management.utils import get_random_secret_key; open('.django-secret-key', 'x', encoding='utf-8').write(get_random_secret_key())"
}

.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

按提示设置本机管理员的用户名和密码。启动后打开 [博客首页](http://127.0.0.1:8000/) 或 [Django 管理后台](http://127.0.0.1:8000/admin/)。按 `Ctrl+C` 停止服务。下次只需在项目根目录执行最后一条命令。

首次访问显示“暂无文章。”是正常情况。Git 仓库不含开发数据库、账号密码和本地密钥。若提示找不到 `.django-secret-key`，请在项目根目录重新执行上面的密钥生成代码。当前配置使用 `DEBUG=True`，仅供本地开发和课程演示。

## 用两篇文章和两个账号复现实验

1. **后台录入。** 在 `/admin/` 登录超级用户，进入“博客文章”，先后添加下表两篇短文。标题和正文由用户填写，作者、发布时间由服务器记录。可以在列表中搜索“Django”或按作者筛选。
2. **公开阅读。** 退出后台，用游客身份打开首页。两篇文章都能读到，较早发布的文章在上方。展开“文章目录”可跳转到正文。游客访问 `/new_post/` 应跳转至登录页。
3. **发布和编辑。** 在 [注册页](http://127.0.0.1:8000/accounts/register/) 注册 Alice。注册后自动登录。发布一篇文章，复制其编辑链接，修改正文并保存。发布时总数增加 1，编辑时总数、作者和发布时间不变。
4. **换账号对照。** 在另一个独立浏览器会话注册 Bob。确认他能阅读 Alice 的文章，但看不到该文的编辑按钮。粘贴刚才复制的链接应得到 404。Bob 发布自己的文章后可以正常编辑。不要假定不同数据库中的文章编号相同。
5. **退出。** 点击“退出登录”，应回到公开首页。再次访问自己的编辑链接，登录成功后会返回原页面。若此时登录的是另一位用户，系统会重新校验作者身份。

| 录入顺序 | 示例标题 | 可直接使用的示例正文 |
|:--:|---|---|
| 1 | 我的第一篇博客 | 今天搭好了博客，接下来会在这里记录学习笔记。 |
| 2 | Django 开发学习记录 | 通过 Django ORM 定义文章模型，再用迁移命令创建数据表。 |

复现实验可以使用自选用户名及正文。报告截图取自开发时的 3 个账号和 6 篇文章。要复现相同数量，管理员再从前台发布一篇，Alice 发布两篇，Bob 发布一篇。

## 路由与权限

| 路径 | 方法 | 行为 |
|---|---|---|
| `/` | GET | 所有人可查看全部文章 |
| `/accounts/register/` | GET、POST | 注册普通用户并自动登录 |
| `/accounts/login/` | GET、POST | 登录后优先返回原页面 |
| `/accounts/logout/` | POST | 结束会话并返回首页 |
| `/new_post/` | GET、POST | 登录后显示发布表单、保存新文章 |
| `/edit_post/<文章编号>/` | GET、POST | 作者可查看并提交编辑表单 |
| `/admin/` | 管理后台 | 使用本机创建的超级用户录入数据 |

编辑视图在构造表单前同时匹配文章主键与当前用户。对于携带有效 CSRF 令牌的请求，未登录时返回 302 并跳转至前台登录页，非作者或文章不存在时返回 404。缺少有效令牌的 POST 请求会先被 CSRF 中间件拦截并返回 403。

## 源码导读

| 文件或目录 | 主要职责 |
|---|---|
| [Blog/](Blog/) | 项目配置、SQLite、时区、登录跳转及总路由 |
| [blogs/models.py](blogs/models.py) | `BlogPost` 包含标题、正文、发布时间及作者外键。发布时间相同时按主键升序排列 |
| [blogs/forms.py](blogs/forms.py) 与 [blogs/views.py](blogs/views.py) | 表单只接收标题和正文。发布绑定当前用户，编辑更新原记录 |
| [blogs/admin.py](blogs/admin.py) | 后台列表、搜索、筛选与作者关联 |
| [accounts/](accounts/) | 用户注册、登录、退出与账号模板 |
| [blogs/templates/](blogs/templates/) | 公共导航、首页、编辑器及权限提示页 |
| [blogs/static/blogs/](blogs/static/blogs/) | 本地 SVG、响应式样式、文章目录与正文字数统计 |

删除用户会级联删除其文章。首页加载全部文章，暂未分页。当前使用的本地 SQLite 文件位于项目根目录。

## 自动化测试

在项目根目录运行。Django 会自动创建隔离的测试数据库，测试结束后将其销毁。无需提前创建管理员或录入文章。

```powershell
.\.venv\Scripts\python.exe manage.py test blogs accounts -v 2
```

| 测试模块 | 用例数 | 核查重点 |
|---|---:|---|
| `blogs.tests` | 9 | 模型、首页排序、发布与编辑、字段验证 |
| `accounts.tests` | 7 | 注册、登录、返回原页面、注销及 CSRF |
| `blogs.test_permissions` | 5 | 跨账号访问、表单处理顺序及数据不变性 |
| `blogs.test_interface` | 4 | 文章锚点、文本转义、单次提示、错误页及表单回填 |
| **合计** | **25** | 正常完成时输出 `OK` |

单独检查作者权限时，执行 `.\.venv\Scripts\python.exe manage.py test blogs.test_permissions -v 2`。其中一项测试让 Bob 携带有效 CSRF 令牌提交 Alice 的编辑表单，检查响应为 404、表单构造次数为零，且请求前后的全部文章字段一致。

## 复核作者查询次数

下列只读实验对应报告中的数据库查询对照。先准备至少 6 篇文章。在 PowerShell 中一次复制整个代码块，输出的三列依次为文章数、逐篇取作者时的 SQL 条数、预先关联作者时的 SQL 条数。每组都核对文章编号和作者名是否一致。

```powershell
$query = @'
from django.db import connection
from django.test.utils import CaptureQueriesContext
from blogs.models import BlogPost

for n in (1, 3, 6):
    samples = []
    for qs in (BlogPost.objects.all(), BlogPost.objects.select_related('owner')):
        with CaptureQueriesContext(connection) as log:
            rows = [(p.pk, p.owner.username) for p in qs[:n]]
        samples.append((rows, len(log)))
    assert samples[0][0] == samples[1][0]
    print(len(rows), samples[0][1], samples[1][1])
'@
.\.venv\Scripts\python.exe manage.py shell -c $query
```

在 6 篇文章的样本上，三行结果分别为 `1 2 1`、`3 4 1` 和 `6 7 1`。计数只覆盖文章及作者读取，不包含会话、页面渲染、网络传输或浏览器加载。
