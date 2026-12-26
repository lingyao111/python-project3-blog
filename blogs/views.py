from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_safe

from .forms import BlogPostForm
from .models import BlogPost


@require_safe
def home(request):
    posts = BlogPost.objects.select_related("owner")
    return render(request, "blogs/home.html", {"posts": posts})


@require_safe
def detail(request, pk):
    post = get_object_or_404(BlogPost.objects.select_related("owner"), pk=pk)
    return render(request, "blogs/detail.html", {"post": post})


@login_required
@require_http_methods(["GET", "POST"])
def new_post(request):
    form = BlogPostForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        post = form.save(commit=False)
        post.owner = request.user
        post.save()
        messages.success(request, f"Post #{post.pk} published.")
        return redirect(post)
    return render(request, "blogs/new.html", {"form": form})


@login_required
@require_http_methods(["GET", "POST"])
def edit_post(request, pk):
    post = get_object_or_404(BlogPost.objects.select_related("owner"), pk=pk)
    # Check both GET and POST before binding any submitted fields.
    if post.owner_id != request.user.pk:
        return render(request, "blogs/forbidden.html", {"post": post}, status=403)

    data = request.POST if request.method == "POST" else None
    form = BlogPostForm(data, instance=post)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"Changes saved to post #{post.pk}.")
        return redirect(post)
    return render(request, "blogs/edit.html", {"form": form, "post": post})
