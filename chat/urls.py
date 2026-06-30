from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("favicon.ico", views.favicon, name="favicon"),
    path("favicon.ico/", views.favicon),
    path("checkview", views.checkview, name="checkview"),
    path("send", views.send, name="send"),
    path("getMessages/<str:room_name>/", views.get_messages, name="get_messages"),
    path("<str:room_name>/", views.room, name="room"),
]
