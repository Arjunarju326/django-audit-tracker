import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'testproject.settings')
django.setup()

from core.models import Post
from auditlog.models import AuditLog

print("Creating a post...")
post = Post.objects.create(title="Hello World", content="My first post")
print(list(AuditLog.objects.all().values('action', 'object_repr', 'changes')))

print("Updating a post...")
post.title = "Hello Universe"
post.save()
print(list(AuditLog.objects.all().order_by('-timestamp').values('action', 'object_repr', 'changes')))

print("Deleting a post...")
post.delete()
print(list(AuditLog.objects.all().order_by('-timestamp').values('action', 'object_repr', 'changes')))
