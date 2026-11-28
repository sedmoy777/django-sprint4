from django.urls import path, include

from . import views

app_name = 'blog'

posts_urls = [
    path('<int:post_id>/', views.post_detail, name='post_detail'),
    path('create/', views.create_post, name='create_post'),
    path('<int:post_id>/edit/', views.edit_post, name='edit_post'),
    path('<int:post_id>/delete/', views.delete_post, name='delete_post'),
]

profile_urls = [
    path('edit/', views.edit_profile, name='edit_profile'),
    path('<str:username>/', views.profile, name='profile'),
]

urlpatterns = [
    path('', views.index, name='index'),
    path('posts/', include(posts_urls)),
    path('category/<slug:category_slug>/', views.category_posts,
         name='category_posts'),
    path('profile/', include(profile_urls)),
]
