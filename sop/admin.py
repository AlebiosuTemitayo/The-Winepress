from django.contrib import admin

from .models import SOPCategory, SOPPage


@admin.register(SOPCategory)
class SOPCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'order', 'created_by')
    ordering = ('order', 'name')


@admin.register(SOPPage)
class SOPPageAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'order', 'updated_at')
    list_filter = ('category',)
    search_fields = ('title', 'content')
