from django.contrib.auth import views as auth_views
from django.urls import path

from . import forms, views

urlpatterns = [
    path("", views.home, name="home"),
    path("sitemap.xml", views.sitemap, name="sitemap"),
    path("robots.txt", views.robots),
    path("google8d059df089f83660.html", views.google_verification),
    path("signup/", views.signup, name="signup"),
    path("login/", views.CampusLoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("password-reset/", auth_views.PasswordResetView.as_view(
        template_name="account_form.html", form_class=forms.SafePasswordResetForm,
        email_template_name="registration/password_reset_email.txt",
        subject_template_name="registration/password_reset_subject.txt",
        extra_context={"title": "Forgot your password?", "button": "Send reset link", "back": True,
                       "intro": "Enter the school email you registered with. If it matches an account, we'll email you a link to choose a new password."}),
         name="password_reset"),
    path("password-reset/sent/", auth_views.PasswordResetDoneView.as_view(template_name="password_reset_done.html"),
         name="password_reset_done"),
    path("reset/<uidb64>/<token>/", auth_views.PasswordResetConfirmView.as_view(
        template_name="account_form.html",
        extra_context={"title": "Choose a new password", "button": "Save new password"}),
         name="password_reset_confirm"),
    path("reset/done/", auth_views.PasswordResetCompleteView.as_view(template_name="password_reset_complete.html"),
         name="password_reset_complete"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("browse/", views.browse, name="browse"),
    path("map/", views.campus_map, name="map"),
    path("report/lost/", views.report, {"kind": "lost"}, name="report_lost"),
    path("report/found/", views.report, {"kind": "found"}, name="report_found"),
    path("item/<int:pk>/", views.item_detail, name="item_detail"),
    path("item/<int:pk>/found-it/", views.found_it, name="found_it"),
    path("photo/<int:pk>/", views.photo, name="photo"),
    path("alerts/", views.alerts, name="alerts"),
    path("desk/", views.desk, name="desk"),
    path("desk/release/<int:pk>/", views.release, name="release"),
]
