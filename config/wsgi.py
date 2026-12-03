"""
WSGI config for config project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

application = get_wsgi_application()


def _ensure_render_sqlite_migrated():
    """Apply pending migrations on Render when using SQLite without build-time migrate."""
    if not os.environ.get("RENDER"):
        return

    from django.conf import settings
    from django.core.management import call_command

    db_cfg = settings.DATABASES.get("default", {})
    if db_cfg.get("ENGINE") != "django.db.backends.sqlite3":
        return

    try:
        call_command("migrate", "--check", verbosity=0)
    except SystemExit:
        call_command("migrate", interactive=False, verbosity=1)


_ensure_render_sqlite_migrated()
