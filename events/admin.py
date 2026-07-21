from django.contrib import admin

from .models import Event, EventAssignment, EventTimelineItem


class EventTimelineItemInline(admin.TabularInline):
    model = EventTimelineItem
    extra = 0


class EventAssignmentInline(admin.TabularInline):
    model = EventAssignment
    extra = 0


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'event_date', 'status', 'coordinator', 'created_by')
    list_filter = ('status',)
    search_fields = ('title', 'location', 'description')
    inlines = [EventTimelineItemInline, EventAssignmentInline]
