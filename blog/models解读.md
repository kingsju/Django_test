# blog/models.py 完全讲解

---

## 整体结构

```python
from django.db import models       # Django 模型核心，所有模型类都继承它
from django.utils import timezone   # Django 时间工具，获取当前时间

class Post(models.Model):          # 继承 models.Model，Django 才知道这是数据库表
    # 字段定义
    # class Meta: 元数据
    # def __str__: 字符串表示
```

---

## 一、导入部分

```python
from django.db import models
```
**必填**。Django 的所有字段类型（CharField、TextField、SlugField 等）都来自 `django.db.models`，不导入就报错。

```python
from django.utils import timezone
```
用于 `publish = models.DateTimeField(default=timezone.now)`，传入当前时间作为默认值。

> **注意：** 之前有个 bug 写成了 `from Django.utils import timezone`，`Django` 大写会报 `No module named 'Django'`。

---

## 二、Status 枚举类（TextChoices）

```python
class Status(models.TextChoices):
    DRAFT = "DF", "Draft"
    PUBLISHED = "PB", "Published"
```

### 2.1 什么是 TextChoices

Django 3.0 引入的枚举类型，用于替代以前的 `choices` 写法：

```python
# 旧写法（Django 3.0之前）
status = models.CharField(max_length=2, choices=[
    ('DF', 'Draft'),
    ('PB', 'Published'),
])

# 新写法（TextChoices，Django 3.0+）
class Status(models.TextChoices):
    DRAFT = "DF", "Draft"
    PUBLISHED = "PB", "Published"
```

### 2.2 每个选项的格式

```python
DRAFT = "DF", "Draft"
#   ↑     ↑      ↑
#  值    存储在数据库中的字符    在Admin/表单中显示的文字
```

- **第一个值** `"DF"`：存入数据库的实际值
- **第二个值** `"Draft"`：在 Admin 下拉菜单、表单验证错误中显示的文字

### 2.3 在字段中如何使用

```python
status = models.CharField(
    max_length=2,
    choices=Status.choices,      # ← 固定写法：枚举类名.choices
    default=Status.DRAFT,        # ← 固定写法：枚举类名.值
)
```

### 2.4 为什么用枚举而不是直接写字符串

```python
# 不用枚举：魔法字符串，分散在代码各处
article.status = 'PB'
if article.status == 'PB':  # 写死字符串，容易拼错
    ...

# 用枚举：统一管理，IDE自动补全，拼写错误会被检测
article.status = Status.PUBLISHED
if article.status == Status.PUBLISHED:  # 智能提示，不会写错
    ...
```

---

## 三、字段逐个解析

### 3.1 title — 标题

```python
title = models.CharField(max_length=250)
```

| 参数 | 值 | 说明 |
|------|-----|------|
| `max_length` | 250 | VARCHAR(250)，数据库最多存250字节 |

**注意：** CharField 必须传 `max_length`，否则报错。`max_length` 同时作用于 Django 验证层和数据库层。

---

### 3.2 slug — URL别名

```python
slug = models.SlugField(max_length=250)
```

**什么是 Slug？**
- URL 友好的字符串，只包含字母、数字、连字符、下划线
- "Hello World!" → slug → `hello-world`
- 用于生成语义化 URL，如 `/blog/hello-world/` 而不是 `/blog/1/`

**为什么用 SlugField 而不是 CharField？**
- SlugField 底层是 VARCHAR
- Django 的 SlugField 自动验证只允许 `a-z、A-Z、0-9、-、_` 字符
- CharField 不做字符校验，任何字符都能存

---

### 3.3 body — 正文

```python
body = models.TextField()
```

- 无长度限制，适合存文章正文
- 对应数据库 TEXT 类型
- 不需要 `max_length`

---

### 3.4 publish — 发布时间

```python
publish = models.DateTimeField(default=timezone.now)
```

| 参数 | 值 | 说明 |
|------|-----|------|
| `default` | `timezone.now` | 如果不传值，默认使用当前时间 |

**timezone.now vs datetime.datetime.now：**
```python
from django.utils import timezone

timezone.now()   # timezone-aware（带时区信息），Django 推荐
datetime.now()   # naive（无时区），可能有时区问题
```

- `default=timezone.now`：创建时自动填入当前时间，但之后**不会**自动更新
- 这是有状态的，取决于你创建文章时是否传入具体时间

---

### 3.5 created — 创建时间

```python
created = models.DateTimeField(auto_now_add=True)
```

| 参数 | 值 | 说明 |
|------|-----|------|
| `auto_now_add` | `True` | 只在**第一次创建**记录时自动写入，之后不再改变 |

**效果：**
- `Post.objects.create(...)` → created 自动填入当前时间
- `post.save()`（更新）→ created **不变**
- `post.created = xxx; post.save()` → **忽略**，auto_now_add=True 时无法手动修改

---

### 3.6 updated — 更新时间

```python
updated = models.DateTimeField(auto_now=True)
```

| 参数 | 值 | 说明 |
|------|-----|------|
| `auto_now` | `True` | **每次保存**（创建或更新）都自动更新为当前时间 |

**效果：**
- `Post.objects.create(...)` → updated 自动填入当前时间
- `post.save()`（更新）→ updated **也**更新为当前时间
- `post.title = '新标题'; post.save()` → updated 字段被更新

---

### 3.7 created vs updated 对比

| 字段 | auto_now_add | auto_now | 创建时 | 更新时 |
|------|-------------|----------|--------|--------|
| `created` | True | - | ✓ 自动填入 | ✗ 不变 |
| `updated` | - | True | ✓ 自动填入 | ✓ 自动更新 |

```python
post = Post.objects.create(title='第一篇')  # created=now, updated=now
post.title = '改标题'
post.save()                                  # created=不变, updated=now
```

---

### 3.8 status — 文章状态

```python
status = models.CharField(
    max_length=2,
    choices=Status.choices,
    default=Status.DRAFT,
)
```

| 参数 | 值 | 说明 |
|------|-----|------|
| `max_length` | 2 | "DF" 或 "PB"，两个字符够了 |
| `choices` | `Status.choices` | 下拉菜单选项 |
| `default` | `Status.DRAFT` | 不传值时默认草稿 |

**choices 的作用：**
- Admin 后台自动生成下拉菜单
- 表单验证时限制只能选这两个值
- 数据库仍然存的是 "DF" / "PB" 字符串

---

## 四、Meta 类（元数据）

```python
class Meta:
    ordering = ("-publish",)
    indexes = [
        models.Index(fields=["-publish"]),
    ]
```

### 4.1 ordering — 默认排序

```python
ordering = ("-publish",)
```

- `"-publish"`：按 publish 字段**降序**（负号表示倒序）
- 最新发布的文章排在最前面（ORDER BY publish DESC）
- **副作用：** 所有 `Post.objects.all()` 查询都会按这个顺序返回，除非手动指定 `order_by()`

### 4.2 indexes — 数据库索引

```python
indexes = [
    models.Index(fields=["-publish"]),
]
```

**为什么要建索引？**
- 如果经常按 `publish` 字段排序/过滤，数据库索引能大幅提升查询速度
- `"publish"`（无负号）= 建立正序索引
- `"-publish"` = 建立倒序索引（对应 ordering 的降序排序）

**注意：** 建索引会增加写操作（INSERT/UPDATE）的开销，所以只给高频查询字段建索引。

---

## 五、`__str__` 方法

```python
def __str__(self):
    return self.title
```

**调用场景：**
- Admin 后台的文章列表，显示文章对象时
- 外键关联的对象下拉菜单中
- `print(post)` 调试输出
- Shell 中 `str(post)` 返回值

**不写 `__str__` 的后果：**
- Admin 后台列表显示 `<Post: Post object (1)>` 而不是文章标题
- 外键下拉全是 `Post object (1)`、`Post object (2)`，无法分辨

---

## 六、整段代码的数据库对应

执行 `makemigrations` + `migrate` 后，Django 在数据库里生成一张 `blog_post` 表：

```sql
CREATE TABLE blog_post (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    title           VARCHAR(250) NOT NULL,
    slug            VARCHAR(250) NOT NULL UNIQUE,
    body            TEXT NOT NULL,
    publish         DATETIME,
    created         DATETIME NOT NULL,
    updated         DATETIME NOT NULL,
    status          VARCHAR(2) NOT NULL DEFAULT 'DF',
);
```

同时 Django 自动为 `slug` 字段添加 UNIQUE 约束（因为 `SlugField` 默认 `unique=False`，但实际项目中通常要保证 slug 唯一）。

---

## 七、常见错误

### 7.1 `Django.utils` 大写

```python
# 错误
from Django.utils import timezone

# 正确
from django.utils import timezone
```

Python 模块名大小写敏感，`Django` 找不到。

### 7.2 `auto_now_add` 和 `default` 混用

```python
# 不要这样写：auto_now_add 已经自动填时间，default 是多余的
publish = models.DateTimeField(default=timezone.now, auto_now_add=True)
```

### 7.3 `max_length` 漏写

```python
# CharField 必须传 max_length，否则报错
title = models.CharField()  # TypeError: CharField requires max_length
```
