from .views import (
    JobListCreateView,
    JobDetailView,
    CandidateApplyView,
    CandidateListView,
    CandidateResumeView,
    CandidateSummaryView,
    jobs_page,
    candidates_page
)

urlpatterns = [
    # Templates
    path('jobs/', jobs_page, name='jobs'),
    path('jobs/<int:job_id>/candidates/', candidates_page, name='candidates'),

    # API
    path('api/jobs/', JobListCreateView.as_view(), name='job-list-create'),
    path('api/jobs/<int:job_id>/', JobDetailView.as_view(), name='job-detail'),
    path('api/jobs/<int:job_id>/apply/', CandidateApplyView.as_view(), name='candidate-apply'),
    path('api/jobs/<int:job_id>/candidates/', CandidateListView.as_view(), name='candidate-list'),
    path('api/jobs/<int:job_id>/candidates/<int:candidate_id>/resume/', CandidateResumeView.as_view(), name='candidate-resume'),
    path('api/jobs/<int:job_id>/candidates/<int:candidate_id>/summary/', CandidateSummaryView.as_view(), name='candidate-summary'),
]