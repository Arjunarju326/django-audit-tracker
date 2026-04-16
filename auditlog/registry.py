from django.db.models.signals import pre_save, post_save, post_delete
from .signals import audit_pre_save, audit_post_save, audit_post_delete

registered_models = set()

def register(model):
    if model in registered_models:
        return
        
    pre_save.connect(audit_pre_save, sender=model)
    post_save.connect(audit_post_save, sender=model)
    post_delete.connect(audit_post_delete, sender=model)
    
    registered_models.add(model)
