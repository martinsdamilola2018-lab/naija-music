import shutil
import tempfile
from importlib import reload

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import clear_url_caches, reverse

import config.urls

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
        data = {'title': 'Eko', 'artist_name': 'Ada', 'audio': audio,
                'owns_rights': 'on', **extra}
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
        self.assertContains(response, reverse('song_audio', args=[self.first.pk]))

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
        self.assertContains(response, reverse('song_audio', args=[self.eko.pk]))
        self.assertNotContains(response, reverse('song_audio', args=[self.pending.pk]))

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
            'title': 'Eko', 'artist_name': 'Ada', 'audio': fake_mp3(),
            'owns_rights': 'on'})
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
        self.assertContains(response, reverse('song_audio', args=[song.pk]))


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class SongFileTests(TestCase):
    """The audio is b'ID3 test audio', which is 14 bytes long."""

    def setUp(self):
        self.ada = User.objects.create_user(username='ada', password='x')
        self.other = User.objects.create_user(username='obi', password='x')
        self.boss = User.objects.create_superuser(username='boss', password='x')

    def make_song(self, status=Song.Status.APPROVED):
        return Song.objects.create(
            title='Eko', artist_name='Ada', audio=fake_mp3(),
            uploader=self.ada, status=status)

    def get(self, song, **headers):
        response = self.client.get(
            reverse('song_audio', args=[song.pk]), headers=headers)
        if response.streaming:
            response.body = b''.join(response.streaming_content)
        else:
            response.body = response.content
        return response

    def test_anyone_can_play_an_approved_song(self):
        response = self.get(self.make_song())

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'audio/mpeg')
        self.assertEqual(response['Accept-Ranges'], 'bytes')
        self.assertIn('private', response['Cache-Control'])
        self.assertEqual(response.body, b'ID3 test audio')

    def test_unapproved_songs_are_hidden_from_other_people(self):
        for status in (Song.Status.PENDING, Song.Status.REJECTED):
            song = self.make_song(status)
            self.assertEqual(self.get(song).status_code, 404)
            self.client.force_login(self.other)
            self.assertEqual(self.get(song).status_code, 404)
            self.client.logout()

    def test_uploader_and_admin_can_play_unapproved_songs(self):
        song = self.make_song(Song.Status.PENDING)
        for user in (self.ada, self.boss):
            self.client.force_login(user)
            self.assertEqual(self.get(song).status_code, 200)

    def test_part_of_a_song_can_be_requested(self):
        song = self.make_song()
        cases = [('bytes=0-1', b'ID', 'bytes 0-1/14'),
                 ('bytes=4-', b'test audio', 'bytes 4-13/14'),
                 ('bytes=-5', b'audio', 'bytes 9-13/14'),
                 ('bytes=9-999', b'audio', 'bytes 9-13/14')]
        for asked, body, content_range in cases:
            with self.subTest(asked):
                response = self.get(song, Range=asked)
                self.assertEqual(response.status_code, 206)
                self.assertEqual(response.body, body)
                self.assertEqual(response['Content-Range'], content_range)
                self.assertEqual(response['Content-Length'], str(len(body)))

    def test_impossible_or_broken_range_does_not_crash(self):
        song = self.make_song()

        response = self.get(song, Range='bytes=100-')

        self.assertEqual(response.status_code, 416)
        self.assertEqual(response['Content-Range'], 'bytes */14')
        for broken in ('bytes=abc', 'bytes=5-2', 'bytes=-', 'lines=1-2'):
            with self.subTest(broken):
                self.assertEqual(self.get(song, Range=broken).status_code, 200)

    def test_missing_file_gives_not_found(self):
        song = self.make_song()
        song.audio.storage.delete(song.audio.name)

        self.assertEqual(self.get(song).status_code, 404)

    def test_media_folder_is_not_open_to_the_web(self):
        song = self.make_song()
        # Build the addresses again with DEBUG on, as on this computer.
        with override_settings(DEBUG=True):
            reload(config.urls)
            clear_url_caches()
            try:
                response = self.client.get(f'/media/{song.audio.name}')
            finally:
                reload(config.urls)
                clear_url_caches()

        self.assertEqual(response.status_code, 404)


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class OwnershipAndReportTests(TestCase):
    def setUp(self):
        ada = User.objects.create_user(username='ada', password='x')
        self.client.force_login(ada)

    def test_upload_without_the_tick_is_refused(self):
        response = self.client.post(reverse('upload'), {
            'title': 'Eko', 'artist_name': 'Ada', 'audio': fake_mp3()})

        self.assertContains(response, 'This field is required.')
        self.assertFalse(Song.objects.exists())

    def test_upload_page_asks_for_confirmation(self):
        response = self.client.get(reverse('upload'))

        self.assertContains(
            response, 'I own this song or have permission to share it')

    def test_every_page_has_a_report_link(self):
        for name in ('home', 'upload', 'my_songs'):
            with self.subTest(name):
                response = self.client.get(reverse(name))

                self.assertContains(response, 'Report a stolen song')
                self.assertContains(
                    response, 'mailto:ahmedmartins2001@gmail.com'
                    '?subject=Report%20a%20stolen%20song')
