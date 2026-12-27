import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Song

User = get_user_model()

# Test uploads go in a throwaway folder, not the real media/ folder.
TEST_MEDIA_ROOT = tempfile.mkdtemp()


def fake_mp3():
    return SimpleUploadedFile('track.mp3', b'ID3 test audio', 'audio/mpeg')


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class SongTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEST_MEDIA_ROOT, ignore_errors=True)

    def setUp(self):
        self.admin = User.objects.create_superuser(
            username='boss', password='Lagos-afrobeat-2026')

    def test_new_song_starts_as_pending(self):
        song = Song.objects.create(
            title='Eko', artist_name='Ada', audio=fake_mp3(),
            uploader=self.admin)

        self.assertEqual(song.status, Song.Status.PENDING)
        self.assertIsNotNone(song.uploaded_at)
        self.assertEqual(str(song), 'Eko by Ada')

    def test_admin_can_add_a_song_by_hand(self):
        self.client.force_login(self.admin)

        response = self.client.post(reverse('admin:songs_song_add'), {
            'title': 'Eko',
            'artist_name': 'Ada',
            'audio': fake_mp3(),
            'uploader': self.admin.pk,
            'status': Song.Status.PENDING,
        })

        self.assertRedirects(response, reverse('admin:songs_song_changelist'))
        self.assertEqual(Song.objects.get().title, 'Eko')


TEN_MB = 10 * 1024 * 1024


def upload_file(name, content):
    return SimpleUploadedFile(name, content, 'audio/mpeg')


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class UploadTests(TestCase):
    def setUp(self):
        self.ada = User.objects.create_user(
            username='ada', password='Lagos-afrobeat-2026')

    def upload(self, audio, **extra):
        data = {'title': 'Eko', 'artist_name': 'Ada', 'audio': audio, **extra}
        return self.client.post(reverse('upload'), data)

    def assertRefused(self, response, message):
        self.assertContains(response, message)
        self.assertFalse(Song.objects.exists())

    def test_logged_out_visitor_is_sent_to_login(self):
        response = self.upload(fake_mp3())

        self.assertRedirects(
            response, f"{reverse('login')}?next={reverse('upload')}")
        self.assertFalse(Song.objects.exists())

    def test_mp3_is_saved_as_pending_for_the_logged_in_user(self):
        self.client.force_login(self.ada)

        response = self.upload(fake_mp3())

        self.assertRedirects(response, reverse('my_songs'))
        song = Song.objects.get()
        self.assertEqual(song.uploader, self.ada)
        self.assertEqual(song.status, Song.Status.PENDING)

    def test_mp3_without_an_id3_tag_is_accepted(self):
        self.client.force_login(self.ada)

        self.upload(upload_file('raw.MP3', b'\xff\xfb\x90\x00' + b'0' * 100))

        self.assertTrue(Song.objects.exists())

    def test_uploader_cannot_approve_their_own_song(self):
        self.client.force_login(self.ada)

        self.upload(fake_mp3(), status=Song.Status.APPROVED)

        self.assertEqual(Song.objects.get().status, Song.Status.PENDING)

    def test_photo_is_refused(self):
        self.client.force_login(self.ada)

        response = self.upload(upload_file('photo.jpg', b'\xff\xd8\xff\xe0'))

        self.assertRefused(response, 'Only MP3 files are allowed.')

    def test_photo_renamed_to_mp3_is_refused(self):
        self.client.force_login(self.ada)

        response = self.upload(upload_file('photo.mp3', b'\xff\xd8\xff\xe0'))

        self.assertRefused(response, 'Only MP3 files are allowed.')

    def test_file_of_exactly_10_mb_is_accepted(self):
        self.client.force_login(self.ada)

        self.upload(upload_file('big.mp3', b'ID3'.ljust(TEN_MB, b'0')))

        self.assertTrue(Song.objects.exists())

    def test_file_over_10_mb_is_refused(self):
        self.client.force_login(self.ada)

        response = self.upload(
            upload_file('big.mp3', b'ID3'.ljust(TEN_MB + 1, b'0')))

        self.assertRefused(response, 'The file is too big.')

    def test_my_songs_shows_only_my_songs_with_status(self):
        other = User.objects.create_user(username='obi', password='x')
        Song.objects.create(title='Mine', artist_name='Ada',
                            audio=fake_mp3(), uploader=self.ada)
        Song.objects.create(title='Theirs', artist_name='Obi',
                            audio=fake_mp3(), uploader=other)
        self.client.force_login(self.ada)

        response = self.client.get(reverse('my_songs'))

        self.assertContains(response, 'Mine')
        self.assertContains(response, 'Pending')
        self.assertNotContains(response, 'Theirs')

    def test_my_songs_needs_login(self):
        response = self.client.get(reverse('my_songs'))

        self.assertRedirects(
            response, f"{reverse('login')}?next={reverse('my_songs')}")


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class AdminApprovalTests(TestCase):
    def setUp(self):
        boss = User.objects.create_superuser(
            username='boss', password='Lagos-afrobeat-2026')
        self.first, self.second, self.untouched = [
            Song.objects.create(title=title, artist_name='Ada',
                                audio=fake_mp3(), uploader=boss)
            for title in ('One', 'Two', 'Three')
        ]
        self.client.force_login(boss)
        self.url = reverse('admin:songs_song_changelist')

    def run_action(self, action):
        self.client.post(self.url, {
            'action': action,
            '_selected_action': [self.first.pk, self.second.pk],
        })
        for song in (self.first, self.second, self.untouched):
            song.refresh_from_db()

    def test_approve_several_songs_at_once(self):
        self.run_action('approve_songs')

        self.assertEqual(self.first.status, Song.Status.APPROVED)
        self.assertEqual(self.second.status, Song.Status.APPROVED)
        self.assertEqual(self.untouched.status, Song.Status.PENDING)

    def test_reject_several_songs_at_once(self):
        self.run_action('reject_songs')

        self.assertEqual(self.first.status, Song.Status.REJECTED)
        self.assertEqual(self.second.status, Song.Status.REJECTED)
        self.assertEqual(self.untouched.status, Song.Status.PENDING)

    def test_list_has_a_player_for_each_song(self):
        response = self.client.get(self.url)

        self.assertContains(response, '<audio', count=3)
        self.assertContains(response, self.first.audio.url)

    def test_list_can_be_filtered_by_status(self):
        Song.objects.filter(pk=self.first.pk).update(status=Song.Status.APPROVED)

        response = self.client.get(self.url, {'status__exact': 'approved'})

        self.assertEqual(list(response.context['cl'].result_list), [self.first])
        self.assertContains(response, 'status__exact=pending')


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class SearchAndPlayTests(TestCase):
    def setUp(self):
        ada = User.objects.create_user(username='ada', password='x')

        def song(title, artist, status):
            return Song.objects.create(
                title=title, artist_name=artist, status=status,
                audio=fake_mp3(), uploader=ada)

        self.eko = song('Eko Nights', 'Tunde', Song.Status.APPROVED)
        self.sun = song('Sunrise', 'Chioma', Song.Status.APPROVED)
        self.pending = song('Eko Pending', 'Tunde', Song.Status.PENDING)
        self.rejected = song('Eko Rejected', 'Tunde', Song.Status.REJECTED)

    def found(self, query=None):
        data = {} if query is None else {'q': query}
        response = self.client.get(reverse('home'), data)
        return set(response.context['songs'])

    def test_home_lists_only_approved_songs(self):
        self.assertEqual(self.found(), {self.eko, self.sun})

    def test_search_by_title_ignores_capitals(self):
        self.assertEqual(self.found('eko'), {self.eko})

    def test_search_by_artist_name(self):
        self.assertEqual(self.found('chio'), {self.sun})

    def test_search_never_shows_unapproved_songs(self):
        self.assertEqual(self.found('Pending'), set())
        self.assertEqual(self.found('Rejected'), set())

    def test_empty_search_shows_all_approved_songs(self):
        self.assertEqual(self.found('   '), {self.eko, self.sun})

    def test_visitor_gets_a_player_for_each_song(self):
        response = self.client.get(reverse('home'))

        self.assertContains(response, '<audio', count=2)
        self.assertContains(response, self.eko.audio.url)
        self.assertNotContains(response, self.pending.audio.url)

    def test_says_when_nothing_matches(self):
        response = self.client.get(reverse('home'), {'q': 'zzz'})

        self.assertContains(response, 'No songs match')


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class WholeJourneyTests(TestCase):
    def test_sign_up_upload_approve_search_play(self):
        password = 'Lagos-afrobeat-2026'
        self.client.post(reverse('signup'), {
            'username': 'ada', 'password1': password, 'password2': password})
        self.client.post(reverse('upload'), {
            'title': 'Eko', 'artist_name': 'Ada', 'audio': fake_mp3()})
        song = Song.objects.get()
        self.client.post(reverse('logout'))
        self.assertNotContains(
            self.client.get(reverse('home'), {'q': 'eko'}), '<audio')

        User.objects.create_superuser(username='boss', password=password)
        self.client.login(username='boss', password=password)
        self.client.post(reverse('admin:songs_song_changelist'), {
            'action': 'approve_songs', '_selected_action': [song.pk]})
        self.client.logout()

        response = self.client.get(reverse('home'), {'q': 'eko'})
        self.assertContains(response, song.audio.url)
