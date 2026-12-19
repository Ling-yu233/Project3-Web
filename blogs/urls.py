from django.urls import path

from . import views


# 应用命名空间
app_name = "blogs"

urlpatterns = [
    # 博客首页
    path("", views.index, name="index"),
]