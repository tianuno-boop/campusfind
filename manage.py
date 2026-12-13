#!/usr/bin/env python
import os, sys


def load_env(path=".env.local"):
    """Tiny .env reader so you can run migrate/createsuperuser against the online database."""
    if not os.path.exists(path):
        return
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


if __name__ == "__main__":
    load_env()
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "campusfind.settings")
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)
