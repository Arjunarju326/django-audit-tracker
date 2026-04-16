from django.contrib import admin
from .models import AuditLog

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['action', 'object_repr', 'content_type', 'user', 'ip_address', 'timestamp']
    list_filter = ['action', 'content_type', 'timestamp']
    search_fields = ['object_repr', 'user__username', 'ip_address', 'object_id']
    readonly_fields = [f.name for f in AuditLog._meta.fields]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
