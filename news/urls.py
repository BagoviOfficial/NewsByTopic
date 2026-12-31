from django.urls import path
from . import views

app_name = "news"
urlpatterns = [
    path("", views.home, name="home"),
    path("access-required/", views.access_required, name="access_required"),
    path("access/<str:token>/", views.access_link, name="access_link"),
    path("topic/<slug:slug>/", views.topic_detail, name="topic"),
]
