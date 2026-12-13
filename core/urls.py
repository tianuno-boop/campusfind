from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("sitemap.xml", views.sitemap, name="sitemap"),
    path("robots.txt", views.robots),
    path("google8d059df089f83660.html", views.google_verification),
    path("signup/", views.signup, name="signup"),
    path("login/", views.CampusLoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("browse/", views.browse, name="browse"),
    path("map/", views.campus_map, name="map"),
    path("report/lost/", views.report, {"kind": "lost"}, name="report_lost"),
    path("report/found/", views.report, {"kind": "found"}, name="report_found"),
    path("photo/<int:pk>/", views.photo, name="photo"),
    path("alerts/", views.alerts, name="alerts"),
    path("desk/", views.desk, name="desk"),
    path("desk/release/<int:pk>/", views.release, name="release"),
]
