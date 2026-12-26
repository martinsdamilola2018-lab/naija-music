from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import SongUploadForm


@login_required
def upload(request):
    if request.method == 'POST':
        form = SongUploadForm(request.POST, request.FILES)
        if form.is_valid():
            song = form.save(commit=False)
            song.uploader = request.user
            song.save()
            messages.success(
                request, f'"{song.title}" was uploaded and is waiting for approval.')
            return redirect('my_songs')
    else:
        form = SongUploadForm()
    return render(request, 'songs/upload.html', {'form': form})


@login_required
def my_songs(request):
    return render(request, 'songs/my_songs.html',
                  {'songs': request.user.songs.all()})
