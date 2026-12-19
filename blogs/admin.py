from django.contrib import admin

from .models import BlogPost


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    """博客文章后台管理。"""

    # 文章列表显示的字段
    list_display = ("title", "owner", "date_added")

    # 支持根据标题和正文搜索
    search_fields = ("title", "text")

    # 支持根据发布时间和作者筛选
    list_filter = ("date_added", "owner")

    # 作者和发布时间设置为只读
    readonly_fields = ("owner", "date_added")

    def save_model(self, request, obj, form, change):
        """新建文章时自动关联当前登录用户。"""
        if not change:
            obj.owner = request.user

        super().save_model(request, obj, form, change)

    def has_change_permission(self, request, obj=None):
        """仅允许作者编辑自己的文章。"""
        if not super().has_change_permission(request, obj):
            return False

        return obj is None or obj.owner_id == request.user.pk
