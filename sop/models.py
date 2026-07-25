from django.conf import settings
from django.db import models


class SOPCategory(models.Model):
    """
    Admin-managed categories (same pattern as inventory.EquipmentCategory) —
    not a fixed list, Admins can add new ones as the department grows.
    """
    name = models.CharField(max_length=100, unique=True)
    order = models.PositiveIntegerField(default=0, help_text='Lower numbers show first.')
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
        related_name='sop_categories_created',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'name']
        verbose_name_plural = 'SOP categories'

    def __str__(self):
        return self.name


class SOPPage(models.Model):
    """
    One SOP document. `content` holds admin-authored HTML (headings, lists,
    tables) — rendered with a scoped stylesheet so authors don't need to
    know Tailwind classes. Editing is Admin-only per the v1 spec; everyone
    approved can read.
    """
    category = models.ForeignKey(SOPCategory, on_delete=models.CASCADE, related_name='pages')
    title = models.CharField(max_length=255)
    content = models.TextField(help_text='HTML content — headings, lists, tables all supported.')
    order = models.PositiveIntegerField(default=0)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
        related_name='sop_pages_created',
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='sop_pages_updated',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'title']

    def __str__(self):
        return f'{self.title} ({self.category})'
