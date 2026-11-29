from django.shortcuts import redirect, render, get_object_or_404
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.core.paginator import Paginator
from django.utils import timezone

from .forms import UserUpdateForm, CommentForm, PostForm
from .models import Post, Category, Comment

User = get_user_model()


def get_post_with_comments():
    return Post.objects.select_related(
        'category', 'location', 'author'
    ).filter(
        is_published=True,
        pub_date__lte=timezone.now(),
        category__is_published=True,
    ).annotate(comment_count=Count('comments')).order_by('-pub_date')


def get_paginator(request, queryset, num_pages=10):
    paginator = Paginator(queryset, num_pages)
    page_number = request.GET.get('page')
    return paginator.get_page(page_number)


def index(request):
    template_name = "blog/index.html"
    post_list = get_post_with_comments()
    page_obj = get_paginator(request, post_list)
    context = {'page_obj': page_obj}
    return render(request, template_name, context)


def post_detail(request, post_id): #done
    template_name = "blog/detail.html"
    post = get_object_or_404(Post, id=post_id)
    if request.user != post.author:
        post = post = get_object_or_404(
            Post,
            id=post_id,
            is_published=True,
            category__is_published=True,
            pub_date__lte=timezone.now()
        )
    form = CommentForm(request.POST or None)
    comments = Comment.objects.select_related('author').filter(post=post)
    context = {
        'post': post,
        'form': form,
        'comments': comments
        }
    return render(request, template_name, context)


def category_posts(request, category_slug):
    template_name = "blog/category.html"
    category = get_object_or_404(
        Category,
        slug=category_slug,
        is_published=True
        )
    post_list = get_post_with_comments().filter(category=category)
    page_obj = get_paginator(request, post_list)
    context = {
        'category': category,
        'page_obj': page_obj
        }
    return render(request, template_name, context)


@login_required
def create_post(request):
    template_name = 'blog/create.html'
    form = PostForm(request.POST or None, files=request.FILES or None)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect('blog:profile', request.user)
    context = {'form': form}
    return render(request, template_name, context)


@login_required
def edit_post(request, post_id):
    template_name = 'blog/create.html'
    post = get_object_or_404(Post, id=post_id)
    if request.user != post.author:
        return redirect('blog:post_detail', post_id)
    form = PostForm(request.POST or None, instance=post)
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id)
    context = {'form': form}
    return render(request, template_name, context)


@login_required
def delete_post(request, post_id):
    template_name = 'blog/create.html'
    post = get_object_or_404(Post, id=post_id)
    if request.user != post.author:
        return redirect('blog:post_detail', post_id)
    form = PostForm(request.POST or None, instance=post)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:index')
    context = {'form': form}
    return render(request, template_name, context)


@login_required
def add_comment(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    form = CommentForm(request.POST or None)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.post = post
        comment.save()
    return redirect('blog:post_detail', post_id)


@login_required
def edit_comment(request, post_id, comment_id):
    template_name = 'blog/comment.html'
    comment = get_object_or_404(Comment, id=comment_id)
    if request.user != comment.author:
        return redirect('blog:post_detail', post_id)
    form = CommentForm(request.POST or None, instance=comment)
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id)
    context = {'comment': comment,
               'form': form}
    return render(request, template_name, context)


@login_required
def delete_comment(request, post_id, comment_id):
    template_name = 'blog/comment.html'
    comment = get_object_or_404(Comment, id=comment_id)
    if request.user != comment.author:
        return redirect('blog:post_detail', post_id)
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id)
    context = {'comment': comment}
    return render(request, template_name, context)


def profile(request, username):
    template_name = 'blog/profile.html'
    profile_user = get_object_or_404(
        User,
        username=username
    )
    posts = Post.objects.select_related('category', 'location', 'author')
    if request.user == profile_user:
        posts = posts.filter(author=profile_user)
    else:
        posts = posts.filter(
            author=profile_user,
            is_published=True,
            category__is_published=True,
            pub_date__lte=timezone.now()
        )
    posts = posts.annotate(comment_count=Count('comments')
                           ).order_by('-pub_date')
    page_obj = get_paginator(request, posts)
    context = {'profile': profile_user,
               'page_obj': page_obj}
    return render(request, template_name, context)


@login_required
def edit_profile(request):
    template_name = 'blog/user.html'
    form = UserUpdateForm(request.POST or None, instance=request.user)
    if form.is_valid():
        form.save()
        return redirect('blog:profile', username=request.user.username)
    context = {'form': form}
    return render(request, template_name, context)
