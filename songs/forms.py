from django import forms

from .models import Song


class SongUploadForm(forms.ModelForm):
    class Meta:
        model = Song
        # Uploader and status are left out so users cannot set them.
        fields = ['title', 'artist_name', 'audio']
        labels = {'audio': 'MP3 file (10 MB maximum)'}
        widgets = {'audio': forms.FileInput(attrs={'accept': '.mp3,audio/mpeg'})}
