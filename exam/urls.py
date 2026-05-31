from django.urls import path
from .views import (
    RegisterCandidateView,
    GetQuestionsView,
    SubmitExamView,
    SubmitFeedbackView,
    DownloadCertificateView
)

urlpatterns = [
    path('register/', RegisterCandidateView.as_view()),
    path('questions/', GetQuestionsView.as_view()),
    path('submit/', SubmitExamView.as_view()),
    path('feedback/', SubmitFeedbackView.as_view()),           # ← new
    path('download-certificate/<int:candidate_id>/', DownloadCertificateView.as_view()),
]