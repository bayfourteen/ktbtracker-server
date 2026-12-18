"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import include, path
from django.views.generic import TemplateView

import ktbtracker.views as views

app_name = "ktbtracker"

urlpatterns = [
    # - - - Home Page - - -
    path("", TemplateView.as_view(template_name="index.html"), name="home"),
    # - - - Accounts - - -
    path("accounts/", views.AccountsUserListView.as_view(), name="user-list"),
    path("accounts/login/", views.AccountsLoginView.as_view(), name="login"),
    path("accounts/logout/", views.AccountsLogoutView.as_view(), name="logout"),
    path("accounts/password_change/", views.AccountsPasswordChangeView.as_view(), name="password_change"),
    path("accounts/password_change/done/", views.AccountsPasswordChangeDoneView.as_view(), name="password_change_done"),
    path("accounts/password_reset/", views.AccountsPasswordResetView.as_view(), name="password_reset"),
    path("accounts/password_reset/done/", views.AccountsPasswordResetDoneView.as_view(), name="password_reset_done"),
    path("accounts/reset/<uidb64>/<token>/", views.AccountsPasswordResetConfirmView.as_view(), name="password_reset_confirm"),
    path("accounts/reset/done/", views.AccountsPasswordResetCompleteView.as_view(), name="password_reset_complete"),
    # - - - Candidates - - -
    path("candidates/", views.CandidatesListView.as_view(), name="candidate-list"),
    path("candidates/add/", views.CandidateCreateView.as_view(), name="candidate-add"),
    path("candidates/<int:pk>/edit/", views.CandidateUpdateView.as_view(), name="candidate-edit"),
    # - - - Cycles - - -
    path("cycles/", views.CyclesListView.as_view(), name="cycle-list"),
    path("cycles/add/", views.CycleCreateView.as_view(), name="cycle-add"),
    path("cycles/<int:pk>/edit/", views.CycleUpdateView.as_view(), name="cycle-edit"),
    # - - - Journals - - -
    path("journals/", views.JournalsListView.as_view(), name="journalpost-list"),
    path("journals/add/", views.JournalsAddView.as_view(), name="journalpost-add"),
    path("journals/<int:pk>/edit/", views.JournalsEditView.as_view(), name="journalpost-edit"),
    # - - - Tracking - - -
    path("tracking/", views.TrackingListView.as_view(), name="tracking-list"),
    path("tracking/add/", views.TrackingAddView.as_view(), name="tracking-add"),
    path("tracking/<int:pk>/edit/", views.TrackingEditView.as_view(), name="tracking-edit"),
]
