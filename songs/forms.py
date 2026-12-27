from django import forms

from .models import Song


class SongUploadForm(forms.ModelForm):
    # Must be ticked to upload. It is a promise, so it is not saved.
    owns_rights = forms.BooleanField(
        label='I own this song or have permission to share it')

    class Meta:
        model = Song
        # Uploader and status are left out so users cannot set them.
        fields = ['title', 'artist_name', 'audio']
        labels = {'audio': 'MP3 file (10 MB maximum)'}
        widgets = {'audio': forms.FileInput(attrs={'accept': '.mp3,audio/mpeg'})}
