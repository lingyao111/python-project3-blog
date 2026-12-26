from django.conf import settings
from django.db import models
from django.urls import reverse


class BlogPost(models.Model):
    title = models.CharField(max_length=160)
    text = models.TextField()
    date_added = models.DateTimeField(auto_now_add=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="blog_posts"
    )

    class Meta:
        ordering = ["-date_added", "-pk"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("blogs:detail", args=[self.pk])
