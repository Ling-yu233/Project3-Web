from django.urls import path

from . import views


# 应用命名空间
app_name = "blogs"

urlpatterns = [
    # 博客首页
    path("", views.index, name="index"),
    path("new_post/", views.new_post, name="new_post"),
    path("edit_post/<int:post_id>/", views.edit_post, name="edit_post"),
]