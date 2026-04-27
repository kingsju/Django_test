from django.db import models
from django.utils import timezone


# Create your models here.
class Post(models.Model):
    # 文章状态枚举类，使用 Django 的 TextChoices 定义固定选项
    class Status(models.TextChoices):
        DRAFT = "DF", "Draft"
        PUBLISHED = "PB", "Published"

    # 标题，最大250字符
    title = models.CharField(max_length=250)
    # URL友好的标题别名，用于文章详情页URL
    # 例如：slug="hello-world" → URL: /blog/hello-world/
    slug = models.SlugField(max_length=250)
    # 文章正文，TextField无长度限制，适合长文本
    body = models.TextField()
    # 发布时间，默认为当前时间
    publish = models.DateTimeField(default=timezone.now)
    # 创建时间，首次保存时自动写入，之后不再改变
    created = models.DateTimeField(auto_now_add=True)
    # 更新时间，每次保存都会自动更新为当前时间
    updated = models.DateTimeField(auto_now=True)
    # 文章状态，使用枚举类定义的选项，默认为草稿
    status = models.CharField(
        max_length=2,
        choices=Status.choices,
        default=Status.DRAFT,
    )

    class Meta:
        # 默认按照发布时间降序排序，最新文章排在前面
        ordering = ("-publish",)
        # 定义数据库索引，优化按发布时间查询的性能
        indexes = [
            models.Index(fields=["-publish"]),
        ]

    def __str__(self):
        # 返回文章标题，用于Admin后台显示、调试打印等场合
        return self.title
