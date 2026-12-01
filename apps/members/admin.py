from django.contrib import admin
from django.contrib.auth.models import User
from .models import Member, SystemNotification, EmailVerificationCode, SupportTicket


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ('member_number', 'full_name', 'phone_number', 'role', 'status', 'linked_user', 'date_joined')
    list_filter = ('role', 'status', 'gender', 'date_joined')
    search_fields = ('member_number', 'first_name', 'last_name', 'phone_number', 'national_id_nida', 'user__username', 'user__email')
    ordering = ('member_number',)
    fieldsets = (
        ('Personal Info', {
            'fields': ('member_number', 'first_name', 'last_name', 'gender', 'national_id_nida', 'user')
        }),
        ('VICOBA Role & Status', {
            'fields': ('role', 'status', 'date_joined')
        }),
        ('Contact Information', {
            'fields': ('phone_number', 'emergency_contact_name', 'emergency_contact_phone')
        }),
        ('Additional Notes', {
            'fields': ('notes',)
        }),
    )

    def linked_user(self, obj):
        if obj.user:
            return f"{obj.user.username} ({obj.user.email or 'Bila Email'})"
        return "⚠️ Hakuna User (Orphaned)"
    linked_user.short_description = "Akaunti ya Kuingia (User)"

    def delete_model(self, request, obj):
        user = obj.user
        super().delete_model(request, obj)
        if user:
            try:
                user.delete()
            except Exception:
                pass

    def delete_queryset(self, request, queryset):
        users = [m.user for m in queryset if m.user]
        super().delete_queryset(request, queryset)
        for u in users:
            try:
                u.delete()
            except Exception:
                pass


@admin.register(SystemNotification)
class SystemNotificationAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'notification_type', 'is_read', 'created_at')
    list_filter = ('notification_type', 'is_read', 'created_at')
    search_fields = ('title', 'message', 'user__username')


@admin.register(EmailVerificationCode)
class EmailVerificationCodeAdmin(admin.ModelAdmin):
    list_display = ('code', 'phone_number', 'email', 'user', 'is_used', 'expires_at', 'created_at')
    list_filter = ('is_used', 'created_at')
    search_fields = ('code', 'phone_number', 'email', 'user__username')


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ('ticket_number', 'sender_name', 'phone_number', 'subject', 'priority', 'status', 'created_at')
    list_filter = ('status', 'priority', 'created_at')
    search_fields = ('ticket_number', 'sender_name', 'phone_number', 'email', 'subject', 'message')
    readonly_fields = ('ticket_number', 'created_at', 'updated_at')


