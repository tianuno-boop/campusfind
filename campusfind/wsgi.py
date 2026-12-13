import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "campusfind.settings")
os.environ.setdefault("USE_POOLED_DB", "1")  # website traffic uses the pooled database address
application = get_wsgi_application()
