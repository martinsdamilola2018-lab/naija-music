from django.urls import path

from . import views

urlpatterns = [
    path('songs/<int:pk>/audio/', views.serve_song, name='song_audio'),
    path('', views.home, name='home'),
    path('upload/', views.upload, name='upload'),
    path('my-songs/', views.my_songs, name='my_songs'),
]
