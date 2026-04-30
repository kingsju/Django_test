# 第 2 课：Model 层（上）—— 字段类型、关系、Meta、CRUD

---

## 一、Model 是什么

Model 是 Django 的**数据层**，用 Python 类描述数据库表结构。

```python
# polls/models.py
from django.db import models

class Question(models.Model):
    question_text = models.CharField(max_length=200)
    pub_date = models.DateTimeField('发布时间')
```

上面这段代码执行后，Django 会在数据库里创建一张叫 `polls_question` 的表，包含两列：`question_text`（字符串）和 `pub_date`（时间）。

**核心原则：** 你只写 Python，Django 负责生成对应的 SQL 并执行。

---

## 二、常用字段类型详解

### 2.1 字符串字段

| 字段         | 对应 SQL     | 说明               | 关键参数                     |
| ------------ | ------------ | ------------------ | ---------------------------- |
| `CharField`  | VARCHAR      | 短字符串           | `max_length` **必填**        |
| `TextField`  | TEXT         | 长文本，无长度限制 | 无需 max_length              |
| `SlugField`  | VARCHAR      | URL 友好的短字符串 | `max_length`，常用于文章别名 |
| `URLField`   | VARCHAR(200) | URL，自动验证格式  | -                            |
| `EmailField` | VARCHAR(254) | 邮箱，自动验证格式 | -                            |

```python
title = models.CharField(max_length=100)           # 标题，最多100字符
content = models.TextField()                        # 文章内容，无限长
slug = models.SlugField(max_length=100, unique=True) # 文章别名，用于URL
```

**注意：** CharField 必须传 `max_length`，Django 会验证长度且映射到数据库 VARCHAR 长度。

### 2.2 数字字段

| 字段                   | 对应 SQL   | 说明                   | 关键参数                       |
| ---------------------- | ---------- | ---------------------- | ------------------------------ |
| `IntegerField`         | INT        | 整数                   | -                              |
| `BigIntegerField`      | BIGINT     | 大整数                 | -                              |
| `PositiveIntegerField` | 无符号 INT | 正整数（≥0）           | -                              |
| `FloatField`           | DOUBLE     | 浮点数                 | -                              |
| `DecimalField`         | NUMERIC    | **精确小数**，用于金额 | `max_digits`, `decimal_places` |

```python
price = models.DecimalField(max_digits=8, decimal_places=2)  # 价格，最多8位，2位小数
rating = models.FloatField()                                   # 评分
views = models.PositiveIntegerField(default=0)                # 浏览量，默认0
```

**金额/汇率等场景必须用 `DecimalField`**，因为浮点数有精度问题：

```python
# 错误：0.1 + 0.2 != 0.3（浮点数精度）
price = models.FloatField()

# 正确：精确计算
price = models.DecimalField(max_digits=8, decimal_places=2)
```

### 2.3 时间字段

| 字段            | 对应 SQL | 说明      | 关键参数                  |
| --------------- | -------- | --------- | ------------------------- |
| `DateField`     | DATE     | 仅日期    | `auto_now_add`/`auto_now` |
| `TimeField`     | TIME     | 仅时间    | -                         |
| `DateTimeField` | DATETIME | 日期+时间 | 同上                      |
| `DurationField` | INTERVAL | 时间间隔  | -                         |

```python
birthday = models.DateField()           # 生日
created_at = models.DateTimeField(auto_now_add=True)  # 创建时自动记录时间
updated_at = models.DateTimeField(auto_now=True)      # 每次保存时自动更新时间
```

**`auto_now_add` vs `auto_now`：**

- `auto_now_add=True`：只在**创建时**自动设为当前时间，之后不变
- `auto_now=True`：**每次保存**（create 或 update）都自动更新为当前时间

### 2.4 布尔与选择字段

```python
is_active = models.BooleanField(default=True)          # 布尔
is_deleted = models.BooleanField(default=False)

# 性别（固定选项）
class Gender(models.TextChoices):
    MALE = 'M', '男'
    FEMALE = 'F', '女'
    OTHER = 'O', '其他'

gender = models.CharField(
    max_length=1,
    choices=Gender.choices,      # 下拉菜单选项
    default=Gender.OTHER,
)
```

`TextChoices` 是 Django 3.0+ 的枚举类型，**choices 参数**让 Admin 和表单自动生成下拉菜单，存储的是 `'M'` / `'F'` 这样的值。

### 2.5 文件与图片字段

```python
avatar = models.ImageField(upload_to='avatars/%Y/%m/', blank=True)
    # upload_to: 上传文件保存路径，支持 strftime 格式化
    # blank=True: 表单验证允许空值（与 null 不同）

document = models.FileField(upload_to='documents/', blank=True)
```

**注意：** 使用 ImageField 需要安装 Pillow：

```bash
uv add Pillow
```

### 2.6 关系字段

关系字段是 Model 层最重要的部分，详见第三节。

---

## 三、字段的通用参数

几乎所有字段都支持这些参数：

| 参数           | 说明                    | 示例                       |
| -------------- | ----------------------- | -------------------------- |
| `verbose_name` | Admin/表单中的显示名    | `verbose_name='用户名'`    |
| `help_text`    | 表单/Admin 中的帮助提示 | `help_text='填写文章标题'` |
| `null`         | 数据库层是否可以 NULL   | `null=True`                |
| `blank`        | 表单验证是否允许空值    | `blank=True`               |
| `default`      | 默认值                  | `default=0`                |
| `unique`       | 是否唯一                | `unique=True`              |
| `db_index`     | 是否在数据库层建立索引  | `db_index=True`            |

**`null` vs `blank` 的区别：**

| 组合                              | 含义                                 |
| --------------------------------- | ------------------------------------ |
| `null=False, blank=False`（默认） | 必填，不能为空                       |
| `null=True, blank=True`           | 可选，数据库存 NULL                  |
| `null=True, blank=False`          | 可选，但数据库存空字符串（一般不用） |
| `null=False, blank=True`          | 可选，表单可空，数据库必须有值       |

**原则：** 字符串字段（CharField/TextField）通常用 `blank=True, null=False`，因为空字符串 `''` 比 NULL 更干净。数字/日期字段才用 `null=True`。

---

## 四、模型的关系（Relationship）

Django 三种关系，对应数据库三种外键：

### 4.1 一对多（ForeignKey）

**场景：** 一篇文章属于一个作者，一个作者有多篇文章。

```python
class Author(models.Model):
    name = models.CharField(max_length=50)

class Article(models.Model):
    title = models.CharField(max_length=200)
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name='articles')
    #                                    ↑ 删除作者时，级联删除其所有文章
```

**关键理解：**

- `ForeignKey` 写在"多"的一侧（Article）
- 第一个参数是关联的模型名（Author）
- `on_delete` **必填**，指定父记录删除时的行为

**`on_delete` 选项：**

| 选项          | 行为                                              |
| ------------- | ------------------------------------------------- |
| `CASCADE`     | 删父记录，子记录也删（级联删除）                  |
| `PROTECT`     | 保护，父记录有子记录则禁止删除                    |
| `SET_NULL`    | 父记录删除，子记录该字段设为 NULL（需 null=True） |
| `SET_DEFAULT` | 父记录删除，子记录该字段设为默认值                |
| `DO_NOTHING`  | 什么都不做（可能造成数据库完整性错误，不推荐）    |

**`related_name='articles'` 的作用：**

```python
# 从 Author 角度反向查询所有文章
author = Author.objects.get(name='张三')
author.articles.all()   # 获取该作者的所有文章
```

如果不设 `related_name`，反向查询的默认名字是 `article_set`（模型名小写 + `_set`）。

### 4.2 一对一（OneToOneField）

**场景：** 用户表和用户扩展信息表（一对一）。

```python
class User(models.Model):
    username = models.CharField(max_length=50)

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField()
    birthday = models.DateField(null=True, blank=True)
```

一对一和一对多的区别：一的一方可以有多个子记录，一对一每个用户只能有一个 Profile。

### 4.3 多对多（ManyToManyField）

**场景：** 一篇文章有多个标签，一个标签有多篇文章。

```python
class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)

class Article(models.Model):
    title = models.CharField(max_length=200)
    tags = models.ManyToManyField(Tag, related_name='articles')
    # 注意：ManyToManyField 放哪边都行，Django 会在数据库自动创建第三张关联表
```

**中间模型（自定义关联表）：**

如果关联表需要额外字段（如关注时间），用 `through` 指定中间模型：

```python
class Follow(models.Model):
    """关注记录表"""
    follower = models.ForeignKey('User', on_delete=models.CASCADE, related_name='following_set')
    followed = models.ForeignKey('User', on_delete=models.CASCADE, related_name='followers_set')
    followed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('follower', 'followed')  # 防止重复关注


class User(models.Model):
    name = models.CharField(max_length=50)
    # following 是指向自己的多对多，通过 Follow 表记录（支持额外字段）
    following = models.ManyToManyField(
        'self',
        through=Follow,
        through_fields=('follower', 'followed'),
        symmetrical=False,
        related_name='followers',
    )
    # symmetrical=False: 关注不自动互关（如 Twitter），True 则互关（如 Facebook）
```

关键点：

- `through_fields`：指定中间模型的哪两列是外键，顺序不能写反
- `unique_together`：防止同一对关注关系重复
- `symmetrical=False`：A 关注 B 不自动让 B 关注 A

### 4.4 自引用外键（树形结构）

**场景：** 评论可以回复评论（嵌套评论）。

```python
class Comment(models.Model):
    content = models.TextField()
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True)
    # 自引用：评论的父评论还是评论
```

### 4.5 关系字段总结

| 关系  | 数据库实现      | Django 字段       | 写在哪侧 |
| ----- | --------------- | ----------------- | -------- |
| 1 : N | 外键            | `ForeignKey`      | 多的一侧 |
| 1 : 1 | 外键 + 唯一约束 | `OneToOneField`   | 任意侧   |
| N : M | 第三张关联表    | `ManyToManyField` | 任意侧   |

---

## 五、Meta 选项

`class Meta` 写在模型里，提供模型级别的配置：

```python
class Article(models.Model):
    title = models.CharField(max_length=200)
    author = models.ForeignKey(Author, on_delete=models.CASCADE)
    views = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'my_article'           # 自定义表名（默认是 app名_模型名）
        ordering = ['-created_at']        # 默认排序：负号表示倒序
        verbose_name = '文章'              # 单数显示名
        verbose_name_plural = '文章列表'    # 复数显示名
        indexes = [                        # 数据库索引
            models.Index(fields=['-created_at']),  # 倒序索引
            models.Index(fields=['author', 'created_at']),
        ]
        unique_together = ['author', 'title']  # 联合唯一约束
        constraints = [                       # 更多约束
            models.CheckConstraint(
                condition=models.Q(views__gte=0),
                name='views_positive'
            )
        ]
```

**常用 Meta 选项：**

| 选项              | 说明                                             |
| ----------------- | ------------------------------------------------ |
| `db_table`        | 自定义表名                                       |
| `ordering`        | 默认查询排序，**注意：每个查询都生效，影响性能** |
| `verbose_name`    | Admin 显示名                                     |
| `indexes`         | 数据库索引列表                                   |
| `unique_together` | 联合唯一约束（已过时，用 `constraints` 代替）    |
| `constraints`     | 高级约束（CheckConstraint 等）                   |
| `abstract = True` | 抽象模型（不建表，供其他模型继承）               |

---

## 六、CRUD 操作（增删改查）

### 6.1 创建（Create）

```python
# 方法1：先实例化再保存
article = Article(title='Django教程', author=author)
article.save()
# → INSERT INTO blog_article (title, author_id, ...) VALUES ('Django教程', 1, ...);

# 方法2：create 直接创建并保存（一步到位）
article = Article.objects.create(title='Django教程', author=author)
# → 同上，一条 SQL 完成，更高效

# 方法3：字典创建（先不保存）
article = Article(**{'title': 'Django教程', 'author': author})
article.save()
# → 同方法1
```

**save() vs create() 的区别：**

- `save()`：通用方法，创建和更新都用它
- `create()`：专门用于创建并保存，少一次 Python 对象构造开销

### 6.2 读取（Read）

```python
# 获取所有
Article.objects.all()
# → SELECT * FROM blog_article;

# 过滤查询
Article.objects.filter(author=author, title__icontains='Django')
# → SELECT * FROM blog_article
#     WHERE author_id = 1 AND title LIKE '%django%';

# 常见查询运算符：
# __exact      精确等于
# __iexact    精确等于（不区分大小写）
# __contains  模糊匹配           → LIKE '%xxx%'
# __icontains 模糊匹配（不区分大小写）
# __gt / __gte / __lt / __lte   大于/大于等于/小于/小于等于
# __startswith / __endswith     以...开头/结尾
# __in = [1, 2, 3]              在列表中
# __isnull = True                为空

# 获取单个（不存在则抛 DoesNotExist 异常）
article = Article.objects.get(pk=1)
# → SELECT * FROM blog_article WHERE id = 1;

# 获取第一条/最后一条
Article.objects.first()   # → LIMIT 1
Article.objects.last()    # → ORDER BY id DESC LIMIT 1

# 计数
Article.objects.filter(author=author).count()
# → SELECT COUNT(*) FROM blog_article WHERE author_id = 1;

# 判断是否存在
Article.objects.filter(title='Django教程').exists()
# → SELECT 1 FROM blog_article WHERE title = 'Django教程' LIMIT 1;

# 切片（分页，LIMIT/OFFSET）
Article.objects.all()[0:10]  # 前10条
# → SELECT * FROM blog_article LIMIT 10 OFFSET 0;
```

### 6.3 更新（Update）

```python
# 方法1：查出来改属性再保存
article = Article.objects.get(pk=1)
article.title = '新标题'
article.save()
# → SELECT * FROM blog_article WHERE id = 1;
# → UPDATE blog_article SET title='新标题', ... WHERE id = 1;

# 方法2：update 批量更新（不走 save，一条 SQL）
Article.objects.filter(author=author).update(title='批量新标题')
# → UPDATE blog_article SET title='批量新标题' WHERE author_id = 1;
# 注意：不触发 post_save 信号

# 方法3：仅更新指定字段（推荐）
article = Article.objects.get(pk=1)
article.title = '新标题'
article.save(update_fields=['title'])
# → SELECT * FROM blog_article WHERE id = 1;
# → UPDATE blog_article SET title='新标题' WHERE id = 1;
```

**update vs save 的关键区别：**

- `save()`：先 SELECT 再 UPDATE，触发 `full_clean()` 和信号
- `update()`：直接 UPDATE，不走 save，不触发 signals
- `update_fields`：只更新指定字段，避免并发覆盖问题，推荐使用

### 6.4 删除（Delete）

```python
# 删除单条
article = Article.objects.get(pk=1)
article.delete()
# → SELECT * FROM blog_article WHERE id = 1;
# → DELETE FROM blog_article WHERE id = 1;
# 返回：(1, {'blog.Article': 1})

# 批量删除
Article.objects.filter(author=author).delete()
# → DELETE FROM blog_article WHERE author_id = 1;
```

---

## 七、`__str__` 方法：为什么每个模型都要定义

### 7.1 什么是 `__str__`

```python
class Category(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name
```

`__str__` 是 Python 的**特殊方法**（也叫 dunder method），在以下场景自动被调用：

- `print(obj)` 时
- `str(obj)` 时
- 字符串插值 `f"{obj}"` 时
- Django Admin、ORM 在展示对象时

### 7.2 在哪里会看到 `__str__` 的效果

**1. Admin 后台列表页**

没有 `__str__` 时，列表里显示的是：

```
Question object (1)
Question object (2)
Question object (3)
```

定义了 `__str__` 后：

```
What's your favorite hobby?
What's the capital of France?
Which phone do you use?
```

**2. 外键下拉选择框**

在 Article 的编辑页面选择 Author 时，下拉菜单显示的是 Author 的 `__str__` 返回值。如果没定义，全是 `User object (1)`、`User object (2)`，完全无法分辨谁是谁。

**3. 调试和日志**

```python
article = Article.objects.get(pk=1)

# 没定义 __str__：<Article: Article object (1)>
# 定义了：'Django教程'
print(article)
```

**4. Shell 交互**

```python
>>> from blog.models import Post
>>> p = Post.objects.first()
>>> str(p)
'Django教程入门'
```

### 7.3 面试重点

面试官可能会问：**`__str__` 和 `__repr__` 的区别？**

- `__str__`：面向用户（end user），在 `print()`、字符串转换时调用
- `__repr__`：面向开发者（developer），在调试、Shell 中显示时调用

Django 模型的调试主要依赖 `__str__`，因为 Django Admin 和 ORM 在展示对象时调用的就是它。

### 7.4 最佳实践

```python
# 简单模型：返回主要标识字段
def __str__(self):
    return self.name

# 复杂模型：返回关键信息组合，方便调试
def __str__(self):
    return f'{self.title} by {self.author.username}'

# 带状态标注
def __str__(self):
    status = '✓' if self.is_published else '✗'
    return f'{status} {self.title}'
```

---

## 八、完整示例：投票系统（polls app）

根据大纲要求，用 polls app 实现一个完整的投票系统（Question/Choice）。

### 8.1 需求分析

- **问题**（Question）：问题文本、发布时间
- **选项**（Choice）：选项文本、票数、关联的问题

**关系：** 一个 Question 有多个 Choice，典型一对多关系。

### 8.2 代码实现

编辑 `polls/models.py`：

```python
from django.db import models


class Question(models.Model):
    """投票问题"""
    question_text = models.CharField(max_length=200, verbose_name='问题内容')
    pub_date = models.DateTimeField(verbose_name='发布时间')

    class Meta:
        verbose_name = '问题'
        verbose_name_plural = '问题列表'

    def __str__(self):
        return self.question_text


class Choice(models.Model):
    """投票选项"""
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,  # 删除问题，级联删除所有选项
        related_name='choices',     # 从 Question 反向查：question.choices.all()
        verbose_name='所属问题',
    )
    choice_text = models.CharField(max_length=200, verbose_name='选项内容')
    votes = models.PositiveIntegerField(default=0, verbose_name='票数')

    class Meta:
        verbose_name = '选项'
        verbose_name_plural = '选项列表'
        ordering = ['id']  # 按插入顺序，不依赖票数排序

    def __str__(self):
        return self.choice_text
```

### 8.3 对应数据库表结构

```
┌──────────────────────┐       ┌──────────────────────┐
│   polls_question      │ 1    N│   polls_choice        │
│──────────────────────│────────│──────────────────────│
│ id (PK, INT)         │        │ id (PK, INT)         │
│ question_text        │        │ question_id (FK) ────┼──→ polls_question.id
│ pub_date (DATETIME)  │        │ choice_text          │
└──────────────────────┘        │ votes (INT, ≥0)      │
                               └──────────────────────┘
```

### 8.4 执行迁移

```bash
uv run python manage.py makemigrations
```

输出：

```
Migrations for 'polls':
  polls/migrations/0001_initial.py
    - Create model Question
    - Create model Choice
```

```bash
uv run python manage.py migrate
```

Django 执行迁移，创建 `db.sqlite3` 文件（如果还没有）。

---

## 九、Field 类型选择参考

```
普通文本（<255字符）  → CharField(max_length=xxx)
长文本（文章/内容）   → TextField()
精确小数（金额）      → DecimalField(max_digits=8, decimal_places=2)
浮点数（评分）        → FloatField
整数（计数）          → PositiveIntegerField
布尔（开关）          → BooleanField
日期                  → DateField / DateTimeField
文件/图片             → FileField / ImageField
选项（固定枚举）       → CharField + choices / TextChoices
```

---

## 练习任务

1. **实现 polls 投票模型**：在 `polls/models.py` 中实现：

   - `Question`：问题文本、发布时间
   - `Choice`：选项文本、票数、关联的 Question（一对多，on_delete=CASCADE）
   - 所有模型加 `__str__` 方法
   - 执行 `makemigrations` 和 `migrate`

2. **设计博客数据模型（选做）**：新建 `blog` app：

   ```bash
   uv run python manage.py startapp blog
   ```

   在 `blog/models.py` 中实现：

   - `Category`：分类名、排序
   - `Tag`：标签名
   - `Post`：标题、正文、作者（ForeignKey User）、分类（ForeignKey，可为空）、标签（ManyToManyField）、浏览量、创建/更新时间、是否发布
   - `Comment`：评论内容、关联 Post、关联 User、评论时间
   - 所有模型加 `__str__` 方法
   - 注册到 `INSTALLED_APPS`，执行迁移

3. **思考题**：
   - `auto_now_add=True` 和 `auto_now=True` 的区别是什么？各用在什么场景？
   - 为什么文章摘要 `excerpt` 要设 `blank=True`？
   - 删除一个 `Category`，关联的文章应该如何处理？（复习 on_delete 选项）
   - `update()` 和 `save(update_fields=[...])` 都能更新字段，它们有什么区别？各在什么场景下用？
