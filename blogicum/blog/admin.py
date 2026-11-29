# Здесь можно зарегистрировать модели в панели администратора.
from django.contrib import admin
from .models import Post, Category, Location, Comment

admin.site.register(Category)
admin.site.register(Location)
admin.site.register(Post)
admin.site.register(Comment)
