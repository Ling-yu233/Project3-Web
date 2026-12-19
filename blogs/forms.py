from django import forms

from .models import BlogPost


class BlogPostForm(forms.ModelForm):
    """作者和发布时间由服务器决定。"""

    class Meta:
        model = BlogPost
        fields = ["title", "text"]
        widgets = {"text": forms.Textarea(attrs={"rows": 10})}
