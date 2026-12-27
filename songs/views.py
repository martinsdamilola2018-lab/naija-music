import re

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import SongUploadForm
from .models import Song


def home(request):
    """Approved songs, narrowed down if the visitor searched for something."""
    query = request.GET.get('q', '').strip()
    songs = Song.objects.filter(status=Song.Status.APPROVED)
    if query:
        # icontains: "contains this text", ignoring capital letters.
        songs = songs.filter(
            Q(title__icontains=query) | Q(artist_name__icontains=query))
    return render(request, 'home.html', {'songs': songs, 'query': query})


def serve_song(request, pk):
    """Send a song's audio, but only to people allowed to hear it."""
    song = get_object_or_404(Song, pk=pk)
    allowed = (song.status == Song.Status.APPROVED
               or request.user == song.uploader
               or request.user.is_staff)
    if not allowed:
        raise Http404  # do not even reveal that the song exists
    try:
        file = song.audio.open('rb')
    except FileNotFoundError:
        raise Http404

    size = song.audio.size
    wanted = _byte_range(request.headers.get('Range', ''), size)
    if wanted is None:
        response = FileResponse(file, content_type='audio/mpeg')
    elif wanted[0] >= size:
        file.close()
        response = HttpResponse(status=416)
        response['Content-Range'] = f'bytes */{size}'
    else:
        start, end = wanted
        with file:
            file.seek(start)
            part = file.read(end - start + 1)  # a song is 10 MB at most
        response = HttpResponse(part, status=206, content_type='audio/mpeg')
        response['Content-Range'] = f'bytes {start}-{end}/{size}'
        response['Content-Length'] = len(part)
    response['Accept-Ranges'] = 'bytes'
    response['Cache-Control'] = 'private'
    return response


def _byte_range(header, size):
    """Turn "bytes=2-5" into (2, 5). None means "send the whole file".

    Phones (iPhones especially) ask for a song in pieces like this.
    """
    match = re.fullmatch(r'bytes=(\d*)-(\d*)', header)
    if not match or match.groups() == ('', ''):
        return None
    first, last = match.groups()
    if not first:  # "bytes=-5": the last 5 bytes
        return max(size - int(last), 0), size - 1
    start = int(first)
    end = min(int(last), size - 1) if last else size - 1
    if last and int(last) < start:
        return None
    return start, end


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
