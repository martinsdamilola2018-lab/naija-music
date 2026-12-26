from django.conf import settings
from django.db import models

from .validators import validate_mp3


class Song(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'

    title = models.CharField(max_length=200)
    artist_name = models.CharField(max_length=200)
    # The database stores only the file's location. The MP3 goes in media/songs/.
    audio = models.FileField(
        upload_to='songs/', max_length=255, validators=[validate_mp3])
    uploader = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='songs')
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PENDING)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-uploaded_at']  # newest first

    def __str__(self):
        return f'{self.title} by {self.artist_name}'
