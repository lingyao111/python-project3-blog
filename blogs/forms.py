from django import forms

from .models import BlogPost


class BlogPostForm(forms.ModelForm):
    class Meta:
        model = BlogPost
        fields = ("title", "text")
        labels = {"text": "Post text"}
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Give your post a title"}),
            "text": forms.Textarea(attrs={"rows": 6, "placeholder": "Write your note here…"}),
        }
