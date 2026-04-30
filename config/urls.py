"""
项目的根 URL 路由配置

urlpatterns 列表将 URL 路径映射到对应的视图函数。
Django 收到 HTTP 请求后，从上到下依次匹配 urlpatterns 中的每一项，
匹配成功则调用对应的视图，都不匹配则返回 404。

更多信息：
https://docs.djangoproject.com/en/6.0/topics/http/urls/

使用示例：
  函数视图：
      1. 导入视图: from my_app import views
      2. 添加路由: path('', views.home, name='home')

  类视图：
      1. 导入视图: from other_app.views import Home
      2. 添加路由: path('', Home.as_view(), name='home')

  引入其他 URL 配置（拆分路由）：
      1. 导入 include: from django.urls import include, path
      2. 添加路由: path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # 管理后台入口，访问 /admin/ 进入 Django Admin
    path('admin/', admin.site.urls),
    # 包含 blog 应用的 URL 配置，访问 /blog/ 进入博客相关页面
    path('blog/', include(('blog.urls', 'blog'), namespace='blog')),
    # 后续自定义路由加在下面，例如：
    # path('', 首页视图, name='home'),
    # path('polls/', include('polls.urls')),
]
