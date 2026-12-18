
from .accounts import (
    AccountsLoginView,
    AccountsLogoutView,
    AccountsPasswordChangeDoneView,
    AccountsPasswordChangeView,
    AccountsPasswordResetCompleteView,
    AccountsPasswordResetConfirmView,
    AccountsPasswordResetDoneView,
    AccountsPasswordResetView,
    AccountsUserListView,
)
from .candidates import CandidateCreateView, CandidatesListView, CandidateUpdateView
from .cycles import CycleCreateView, CyclesListView, CycleUpdateView
from .journals import JournalsAddView, JournalsEditView, JournalsListView
from .tracking import TrackingAddView, TrackingEditView, TrackingListView
