from django.contrib import admin

from .models import Post


# 将 Post 模型注册到 Django Admin 后台，使其可以通过后台界面进行管理
@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "slug",
        "author",
        "publish",
        "status",
    )  # 在列表页显示的字段
    list_filter = (
        "status",
        "created",
        "publish",
        "author",
    )  # 过滤器，允许按状态、创建时间、发布时间和作者进行过滤
    search_fields = (
        "title",
        "body",
    )  # 搜索字段，允许通过标题和正文进行搜索
    prepopulated_fields = {
        "slug": ("title",)
    }  # 自动填充 slug 字段，基于 title 字段的值
    raw_id_fields = (
        "author",
    )  # 使用原始 ID 字段来选择作者，适用于大量数据的情况
    date_hierarchy = "publish"  # 在列表页顶部显示一个日期层次导航，基于 publish 字段
    ordering = ("status", "publish")  # 默认

# Register your models here.
