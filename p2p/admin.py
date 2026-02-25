from django.contrib import admin
from .models import *

# ✅ Profile
class ProfileAdmin(admin.ModelAdmin):
    list_display = ( "user", "role","bio","skills","experience","education","interest")  # must exist in Profile
    list_filter = ("role",)   # filter by mentor/mentee
admin.site.register(Profile, ProfileAdmin)

# ✅ Materials
@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'mentor', 'uploaded_at')
    search_fields = ('title', 'mentor__username')
  

@admin.register(SessionRequest)
class SessionRequestAdmin(admin.ModelAdmin):
    list_display = ('mentee', 'mentor', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('mentee__user__username', 'mentor__user__username')
    ordering = ('-created_at',)
    actions = ['approve_requests', 'reject_requests']

    @admin.action(description="Approve selected session requests")
    def approve_requests(self, request, queryset):
        queryset.update(status='approved')

    @admin.action(description="Reject selected session requests")
    def reject_requests(self, request, queryset):
        queryset.update(status='rejected')

@admin.register(Availability)
class AvailabilityAdmin(admin.ModelAdmin):
    list_display = ('mentor', 'day_of_week', 'start_time', 'end_time')
    list_filter = ('day_of_week',)
    search_fields = ('mentor__user__username',)

