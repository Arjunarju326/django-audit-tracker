# Django Audit Log Plugin

A reusable, plug-and-play Django application that automatically tracks and logs model changes. It captures the exact 'before' and 'after' JSON deltas, alongside the active request User and IP Address making the changes.

## How to Install in Your Project

Because this module is completely decoupled, you can integrate it easily without needing to modify your target models.

### 1. Copy the Application
Move the `auditlog/` folder from this project repository directly into your target project directory (where your other apps like `core` or `store` reside).

### 2. Update Configuration
Open your target project's `settings.py` and register the app and middleware:

```python
INSTALLED_APPS = [
    # ... your existing apps ...
    'auditlog',
]

MIDDLEWARE = [
    # ... your existing middleware ...
    'django.contrib.sessions.middleware.SessionMiddleware',
    # Ensure AuthenticationMiddleware runs before AuditLogMiddleware
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'auditlog.middleware.AuditLogMiddleware',
]
```

### 3. Run Migrations
Generate the audit logging schema in your database by running:

```bash
python manage.py makemigrations auditlog
python manage.py migrate
```

### 4. Register Target Models
You do not need to add mixins to your actual models. Instead, link them dynamically in any of your app's `apps.py` files.

*Example configuring it inside a `store/apps.py` file:*

```python
from django.apps import AppConfig

class StoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'store'

    # The ready() method is executed right as Django boots up
    def ready(self):
        # Import the central registry utility
        from auditlog import registry
        
        # Import the target models you explicitly want to track
        from .models import Book, Category
        
        # Register them with the plugin
        registry.register(Book)
        registry.register(Category)
```

## How It Works

Once your models are registered:
- **Creating an Object:** Leaves a `CREATE` mark and records the entire new model in the `changes` JSON diff.
- **Updating an Object:** Evaluates exactly which fields changed and saves an `UPDATE` log showing only `{"field": {"old": "val", "new": "val"}}`.
- **Deleting an Object:** Generates a `DELETE` event holding a snapshot of the final serialized model data.

You can securely view all of these tracked events using the standard Django Admin interface, as it spins up a read-only `AuditLog` dashboard automatically.
