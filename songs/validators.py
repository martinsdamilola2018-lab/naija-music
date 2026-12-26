from django.core.exceptions import ValidationError

MAX_SIZE = 10 * 1024 * 1024  # 10 MB


def validate_mp3(file):
    """Refuse anything that is not an MP3 of 10 MB or less."""
    # A file that is already saved was checked when it was uploaded.
    if getattr(file, '_committed', False):
        return

    if file.size > MAX_SIZE:
        raise ValidationError('The file is too big. The limit is 10 MB.')

    file.seek(0)
    start = file.read(3)
    file.seek(0)  # rewind so the whole file gets saved

    # An MP3 begins with an "ID3" tag (song details) or directly with audio.
    has_tag = start == b'ID3'
    is_audio = (len(start) >= 2 and start[0] == 0xFF
                and start[1] & 0xE0 == 0xE0 and start[1] & 0x06 == 0x02)

    if not file.name.lower().endswith('.mp3') or not (has_tag or is_audio):
        raise ValidationError('Only MP3 files are allowed.')
