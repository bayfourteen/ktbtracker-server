
from django.db import models
from django.utils.translation import gettext_lazy as _

from config import settings


class JournalPost(models.Model):
    class Meta:
        verbose_name = _("Journal Post")
        verbose_name_plural = _("Journal Posts")

    title = models.CharField(max_length=255)
    alias = models.CharField(max_length=255)
    content = models.TextField(blank=True, null=True)
    published = models.BooleanField(default=False)  # This field type is a guess.
    # -- Metadata --
    created = models.DateTimeField(auto_now_add=True)
    created_by = models.IntegerField(default=0)
    modified = models.DateTimeField(auto_now=True)
    modified_by = models.IntegerField(default=0)
    # -- ORM Relationships --
    user = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, related_name="journal_posts")
