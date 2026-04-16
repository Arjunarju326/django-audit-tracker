from django.contrib.contenttypes.models import ContentType
from .models import AuditLog
from .middleware import get_current_user, get_current_ip

def get_cleaned_fields(instance):
    fields = {}
    for field in instance._meta.fields:
        fields[field.name] = str(getattr(instance, field.name))
    return fields

def audit_pre_save(sender, instance, **kwargs):
    if not instance.pk:
        instance._is_new = True
        return
    instance._is_new = False
    
    try:
        old_instance = sender.objects.get(pk=instance.pk)
        instance._old_fields = get_cleaned_fields(old_instance)
    except sender.DoesNotExist:
        instance._old_fields = {}

def audit_post_save(sender, instance, created, **kwargs):
    new_fields = get_cleaned_fields(instance)
    changes = {}
    
    action = 'CREATE' if created else 'UPDATE'
    
    if created:
        changes = {'new': new_fields}
    else:
        old_fields = getattr(instance, '_old_fields', {})
        for key, new_val in new_fields.items():
            old_val = old_fields.get(key)
            if old_val != new_val:
                changes[key] = {'old': old_val, 'new': new_val}
                
    if not changes and not created:
        return
        
    ctype = ContentType.objects.get_for_model(instance)
    AuditLog.objects.create(
        user=get_current_user(),
        ip_address=get_current_ip(),
        action=action,
        content_type=ctype,
        object_id=str(instance.pk),
        object_repr=str(instance),
        changes=changes
    )

def audit_post_delete(sender, instance, **kwargs):
    ctype = ContentType.objects.get_for_model(instance)
    AuditLog.objects.create(
        user=get_current_user(),
        ip_address=get_current_ip(),
        action='DELETE',
        content_type=ctype,
        object_id=str(instance.pk),
        object_repr=str(instance),
        changes={'deleted': get_cleaned_fields(instance)}
    )
