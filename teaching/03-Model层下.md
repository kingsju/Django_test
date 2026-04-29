# 第3课：Model 层（下）—— QuerySet 进阶、事务、索引、原生 SQL

---

## 一、回顾：QuerySet 是什么

```python
Post.objects.all()        # 返回 QuerySet，类似「还没执行的 SQL」
Post.objects.all()[:10]   # 切片后才执行
list(Post.objects.all())  # 强制立即执行
```

**QuerySet 是惰性的**——你不「消费」它，它不查数据库。以下操作会触发查询：

```python
for post in Post.objects.all():   # 迭代
    print(post.title)

len(Post.objects.all())           # 求长度
list(Post.objects.all())          # 转列表
Post.objects.all().exists()       # 判断是否有结果
```

---

## 二、F 表达式：在数据库层面做运算

### 2.1 问题场景

你想把所有文章的浏览量加 1，新手写法：

```python
post = Post.objects.get(id=1)
post.views = post.views + 1   # Python 层面 +1，两次操作
post.save()
```

**问题：** 如果两个人同时读到了 views=100，各自 +1，都存成 101，结果少了 1。这叫**竞态条件**。

### 2.2 F 表达式的正确写法

```python
from django.db.models import F

Post.objects.filter(id=1).update(views=F('views') + 1)
```

生成的 SQL：

```sql
UPDATE blog_post SET views = views + 1 WHERE id = 1;
```

**一条 SQL 完成，数据库原子操作，不受并发影响。**

### 2.3 F 表达式的其他用法

```python
# 比较两个字段
Post.objects.filter(views__gt=F('comments_count'))

# 字符串拼接
Post.objects.update(slug=F('title'))

# 同时更新多个字段
Post.objects.filter(id=1).update(
    views=F('views') + 1,
    title=F('title') + ' (updated)'
)
```

---

## 三、Q 对象：复杂条件查询

### 3.1 问题：filter 多个条件默认是 AND

```python
# 查标题含 'Django' 且 状态为已发布
Post.objects.filter(title__icontains='Django', status='PB')
# → WHERE title LIKE '%Django%' AND status = 'PB'
```

如果我要 OR 呢？「标题含 Django **或者** 正文含 Python」？

### 3.2 Q 对象实现 OR / NOT

```python
from django.db.models import Q

# OR 查询
Post.objects.filter(
    Q(title__icontains='Django') | Q(body__icontains='Python')
)
# → WHERE title LIKE '%Django%' OR body LIKE '%Python%'

# AND 查询（和普通 filter 一样）
Post.objects.filter(
    Q(title__icontains='Django') & Q(status='PB')
)

# NOT 查询
Post.objects.filter(~Q(status='PB'))
# → WHERE NOT status = 'PB'

# 复杂组合：查(标题含Django 且 已发布) 或 (作者是admin)
Post.objects.filter(
    (Q(title__icontains='Django') & Q(status='PB')) | Q(author__username='admin')
)
```

### 3.3 Q 对象 + 普通 filter 混用

```python
Post.objects.filter(
    Q(title__icontains='Django') | Q(body__icontains='Python'),
    status='PB'  # 这个自动是 AND
)
# → WHERE (title LIKE '%Django%' OR body LIKE '%Python%') AND status = 'PB'
```

---

## 四、聚合与注解：统计和分组

### 4.1 聚合（Aggregate）：全表统计

```python
from django.db.models import Count, Sum, Avg, Max, Min

# 一共有多少文章
Post.objects.aggregate(total=Count('id'))
# → SELECT COUNT(id) AS total FROM blog_post;
# → {'total': 10}

# 总浏览量、平均浏览量
Post.objects.aggregate(
    total_views=Sum('views'),
    avg_views=Avg('views'),
)
# → SELECT SUM(views), AVG(views) FROM blog_post;
```

### 4.2 注解（Annotate）：按分组统计（面试高频）

```python
# 每个作者写了多少文章
from django.db.models import Count

authors = User.objects.annotate(post_count=Count('blog_posts'))
# → SELECT auth_user.*, COUNT(blog_post.id) AS post_count
#   FROM auth_user LEFT JOIN blog_post ON ...
#   GROUP BY auth_user.id;

for author in authors:
    print(f'{author.username} 写了 {author.post_count} 篇文章')
```

**annotate 给 QuerySet 中每行附加计算字段**，aggregate 是对全表算一个值。这个区别面试常问。

### 4.3 分组后筛选

```python
# 找出写了超过 3 篇文章的作者
User.objects.annotate(post_count=Count('blog_posts')).filter(post_count__gt=3)

# 找出最新的文章（每篇文章的最近评论时间）
Post.objects.annotate(
    latest_comment=Max('comments__created_at')
)
```

---

## 五、select_related 和 prefetch_related（面试必问）

### 5.1 N+1 问题

```python
# 列出所有文章及作者名
for post in Post.objects.all():
    print(post.author.username)   # 每次都查一次 User 表！
```

SQL 执行情况：

```sql
-- Post.objects.all() → 第 1 条查询
SELECT * FROM blog_post;

-- 然后每篇文一条额外查询：
SELECT * FROM auth_user WHERE id = 1;   -- 第 2 条（N+1 的 +1）
SELECT * FROM auth_user WHERE id = 1;   -- 第 3 条
SELECT * FROM auth_user WHERE id = 1;   -- 第 4 条
...
```

10 篇文章 = 11 条查询，100 篇 = 101 条。**N+1 问题。**

### 5.2 select_related：一对多/一对一，JOIN 一次搞定

```python
for post in Post.objects.select_related('author').all():
    print(post.author.username)   # 不额外查了！
```

生成 SQL：

```sql
SELECT blog_post.*, auth_user.*
FROM blog_post
INNER JOIN auth_user ON blog_post.author_id = auth_user.id;
```

**只查一次。** select_related 用 JOIN，适用于外键（ForeignKey）和一对一（OneToOneField）。

### 5.3 prefetch_related：多对多/反向关联

JOIN 不能处理多对多（会重复行），所以用 `prefetch_related`：

```python
# 列出所有文章及标签
posts = Post.objects.prefetch_related('tags').all()
```

执行两条 SQL：

```sql
SELECT * FROM blog_post;                              -- 第 1 条
SELECT * FROM blog_tag WHERE id IN (1, 2, 3, ...);   -- 第 2 条
```

Django 在 Python 里把标签和文章匹配好，不产生 N+1。

### 5.4 选择规则

| 关系类型 | 用什么 | 原理 |
|---------|--------|------|
| ForeignKey | `select_related` | SQL JOIN |
| OneToOneField | `select_related` | SQL JOIN |
| ManyToManyField | `prefetch_related` | 两次查询，Python 拼接 |
| 反向 ForeignKey | `prefetch_related` | 同上 |

---

## 六、自定义 Manager：封装常用查询

目前 `Post.published.all()` 让你困惑过——这个 `published` 是自定义 Manager。

```python
# models.py
class PublishedManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(status=Post.Status.PUBLISHED)

class Post(models.Model):
    # ... 字段定义 ...
    objects = models.Manager()          # 默认管理器（查全部）
    published = PublishedManager()      # 自定义管理器（只查已发布）
```

效果：

```python
Post.objects.all()      # 查所有（包括草稿）
Post.published.all()    # 只查已发布
```

常用场景：软删除（`is_deleted=False`）、已发布、有效数据等。

---

## 七、事务：保证数据一致性

### 7.1 转账问题

```python
# 用户 A 给用户 B 转账 100 元
a.balance -= 100
a.save()           # 第一步成功
# ↑ 如果这里出错了（宕机、网络断开）
b.balance += 100
b.save()           # 第二步没执行 → 钱丢了！
```

### 7.2 Django 事务写法

```python
from django.db import transaction

@transaction.atomic
def transfer(from_user, to_user, amount):
    from_user.balance -= amount
    from_user.save()
    to_user.balance += amount
    to_user.save()
    # 函数正常结束 → 提交
    # 任意一步抛异常 → 自动回滚
```

也可以用 `with`：

```python
with transaction.atomic():
    from_user.balance -= amount
    from_user.save()
    to_user.balance += amount
    to_user.save()
```

**要么全成功，要么全撤销。** 数据库四大特性（ACID）的 A（原子性）。

---

## 八、索引：让查询变快

你 models.py 里已经有一个索引的例子：

```python
class Meta:
    indexes = [
        models.Index(fields=['-publish']),
    ]
```

### 8.1 什么时候加索引

| 场景 | 是否加索引 |
|------|-----------|
| 主键（id） | 自动有 |
| 经常 WHERE 的字段 | **加** |
| 经常 ORDER BY 的字段 | **加** |
| 经常 JOIN 的字段（外键） | Django 自动加 |
| 可选字段（取值分散少） | 不加，索引不生效 |

### 8.2 联合索引

```python
# 经常按「作者 + 状态」查
indexes = [
    models.Index(fields=['author', 'status']),
]
# 加速：WHERE author_id=1 AND status='PB'
# 但不加速：WHERE status='PB'（跳过了第一个字段）
```

---

## 九、原生 SQL：ORM 不够用的时候

### 9.1 raw()：直接写 SQL

```python
# 复杂报表，ORM 写出来太长
posts = Post.objects.raw('''
    SELECT * FROM blog_post
    WHERE publish > %s
    ORDER BY views DESC
''', ['2024-01-01'])

for post in posts:
    print(post.title)  # 返回的还是 Post 对象
```

### 9.2 cursor：完全自定义

```python
from django.db import connection

with connection.cursor() as cursor:
    cursor.execute('UPDATE blog_post SET views = 0 WHERE id = %s', [1])
    print(cursor.rowcount)  # 影响行数
```

### 9.3 什么时候用原生 SQL

- 复杂的报表 / 统计查询（ORM 写出来又慢又难读）
- 批量更新数据（ORM 逐条更新太慢）
- 数据库特有的功能（PostGIS 空间查询等）

**原则：能用 ORM 用 ORM，不够了才上原生 SQL。** 你学 Django 面试时，面试官更想看你懂 ORM 而不是全写裸 SQL。

---

## 练习任务

1. **F 表达式练习**：在 shell 中给某篇文章浏览量 +5，用 F 表达式一条语句完成
2. **Q 对象练习**：查询标题含 'post' 或正文含 'post' 且状态为已发布的文章
3. **聚合练习**：统计已发布文章总数和总浏览量
4. **注释练习**：统计每个作者的文章数量
5. **N+1 修复**：写一段代码列出所有文章标题 + 作者名，先用 `select_related` 优化，用 `connection.queries` 对比 SQL 数量
6. **思考题**：`select_related` 和 `prefetch_related` 的区别是什么？各适用于什么关系类型？