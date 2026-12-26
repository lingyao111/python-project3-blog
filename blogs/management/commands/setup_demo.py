"""Prepare local demo accounts. The two initial posts are entered in admin."""
import json
import secrets

from django.conf import settings
from blogs.models import BlogPost

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction


class Command(BaseCommand):
    help = "Create yao (superuser), mina and kai with random local passwords."

    def add_arguments(self, parser):
        parser.add_argument("--with-posts", action="store_true",
                            help="Load examples only if there are no posts.")

    @transaction.atomic
    def handle(self, *args, **options):
        users = get_user_model().objects
        for name in ("yao", "mina", "kai"):
            if users.filter(username=name).exists():
                self.stdout.write(f"{name}: already exists, left unchanged")
                continue
            password = secrets.token_urlsafe(12)
            create = users.create_superuser if name == "yao" else users.create_user
            create(username=name, password=password)
            self.stdout.write(f"{name}: {password}")
        self.stdout.write("Keep the generated passwords in a private place.")
        if options["with_posts"]:
            if BlogPost.objects.exists():
                self.stdout.write("Posts already exist. No examples added.")
                return
            author = users.get(username="yao")
            if not author.is_superuser:
                self.stdout.write("Existing yao is not a superuser. No examples added.")
                return
            data = (settings.BASE_DIR / "examples.json").read_text(encoding="utf-8")
            for article in json.loads(data):
                BlogPost.objects.create(owner=author, **article)
            self.stdout.write("Loaded the sample posts.")
        else:
            self.stdout.write("Use /admin/ to add the two sample posts from examples.json.")
