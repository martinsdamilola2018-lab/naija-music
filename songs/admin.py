from django.contrib import admin
from django.utils.html import format_html

from .models import Song


@admin.register(Song)
class SongAdmin(admin.ModelAdmin):
    list_display = ['title', 'artist_name', 'listen', 'status', 'uploader',
                    'uploaded_at']
    list_filter = ['status']
    search_fields = ['title', 'artist_name']
    actions = ['approve_songs', 'reject_songs']

    @admin.display(description='Listen')
    def listen(self, song):
        # format_html escapes the address, so a file name cannot inject HTML.
        return format_html(
            '<audio controls preload="none" src="{}"></audio>', song.audio.url)

    @admin.action(description='Approve selected songs', permissions=['change'])
    def approve_songs(self, request, queryset):
        count = queryset.update(status=Song.Status.APPROVED)
        self.message_user(request, f'Approved {count} song(s).')

    @admin.action(description='Reject selected songs', permissions=['change'])
    def reject_songs(self, request, queryset):
        count = queryset.update(status=Song.Status.REJECTED)
        self.message_user(request, f'Rejected {count} song(s).')
