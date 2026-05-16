from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Job, Candidate
from .serializers import JobSerializer, CandidateSerializer
from .utils import calculate_score
from django.core.paginator import Paginator


class JobListCreateView(APIView):
    """
    GET  /api/jobs/  → list all jobs
    POST /api/jobs/  → create a new job
    """
    def get(self, request):
        jobs = Job.objects.all().order_by('-created_at')
        serializer = JobSerializer(jobs, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = JobSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class JobDetailView(APIView):
    """
    GET    /api/jobs/<job_id>/  → get single job
    PUT    /api/jobs/<job_id>/  → update job
    DELETE /api/jobs/<job_id>/  → delete job
    """
    def get(self, request, job_id):
        try:
            job = Job.objects.get(id=job_id)
        except Job.DoesNotExist:
            return Response(
                {"error": "Job not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = JobSerializer(job)
        return Response(serializer.data)

    def put(self, request, job_id):
        try:
            job = Job.objects.get(id=job_id)
        except Job.DoesNotExist:
            return Response(
                {"error": "Job not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = JobSerializer(job, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, job_id):
        try:
            job = Job.objects.get(id=job_id)
        except Job.DoesNotExist:
            return Response(
                {"error": "Job not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        job.delete()
        return Response(
            {"message": "Job deleted successfully"},
            status=status.HTTP_204_NO_CONTENT
        )


class CandidateApplyView(APIView):
    """
    GET  /api/jobs/<job_id>/apply/  → show job details
    POST /api/jobs/<job_id>/apply/  → candidate applies to a job
    """
    def get(self, request, job_id):
        try:
            job = Job.objects.get(id=job_id)
        except Job.DoesNotExist:
            return Response(
                {"error": "Job not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = JobSerializer(job)
        return Response(serializer.data)

    def post(self, request, job_id):
        try:
            job = Job.objects.get(id=job_id)
        except Job.DoesNotExist:
            return Response(
                {"error": "Job not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        email = request.data.get('email')
        if not email:
            return Response(
                {"error": "Email is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if Candidate.objects.filter(job=job, email=email).exists():
            return Response(
                {"error": "You have already applied for this job"},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = CandidateSerializer(data=request.data)
        if serializer.is_valid():
            candidate_skills = serializer.validated_data.get('skills', [])
            score = calculate_score(job.required_skills, candidate_skills)
            candidate = serializer.save(job=job, score=score)
            return Response(CandidateSerializer(candidate).data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CandidateListView(APIView):
    """
    GET /api/jobs/<job_id>/candidates/  → list candidates sorted by score
    GET /api/jobs/<job_id>/candidates/?score_gt=50  → filter by score
    """
    def get(self, request, job_id):
        try:
            job = Job.objects.get(id=job_id)
        except Job.DoesNotExist:
            return Response(
                {"error": "Job not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        score_gt = request.query_params.get('score_gt')
        candidates = Candidate.objects.filter(job=job).order_by('-score')

        if score_gt:
            try:
                candidates = candidates.filter(score__gte=float(score_gt))
            except ValueError:
                return Response(
                    {"error": "score_gt must be a number"},
                    status=status.HTTP_400_BAD_REQUEST
                )

        serializer = CandidateSerializer(candidates, many=True)
        return Response(serializer.data)


@login_required(login_url='/login/')
def jobs_page(request):
    search = request.GET.get('search', '')
    jobs = Job.objects.all().order_by('-created_at')
    if search:
        jobs = jobs.filter(title__icontains=search)
    return render(request, 'jobs.html', {'jobs': jobs, 'search': search})


from django.core.paginator import Paginator

@login_required(login_url='/login/')
def candidates_page(request, job_id):
    try:
        job = Job.objects.get(id=job_id)
    except Job.DoesNotExist:
        return render(request, 'candidates.html', {'error': 'Job not found'})

    score_gt = request.GET.get('score_gt')
    search = request.GET.get('search', '')
    candidates = Candidate.objects.filter(job=job).order_by('-score')

    if score_gt:
        candidates = candidates.filter(score__gte=float(score_gt))

    if search:
        candidates = candidates.filter(name__icontains=search)

    # pagination - 5 candidates per page
    paginator = Paginator(candidates, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'candidates.html', {
        'job': job,
        'candidates': page_obj,
        'page_obj': page_obj,
        'score_gt': score_gt or '',
        'search': search,
    })
    
def delete(self, request, job_id):
    try:
        job = Job.objects.get(id=job_id)
    except Job.DoesNotExist:
        return Response(
            {"error": "Job not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    job.delete()  # CASCADE will auto delete candidates + notifications
    return Response(
        {"message": "Job deleted successfully"},
        status=status.HTTP_204_NO_CONTENT
    )
    
class CandidateResumeView(APIView):
    """
    PATCH /api/jobs/<job_id>/candidates/<candidate_id>/resume/  → upload resume
    """
    def patch(self, request, job_id, candidate_id):
        try:
            candidate = Candidate.objects.get(id=candidate_id, job_id=job_id)
        except Candidate.DoesNotExist:
            return Response(
                {"error": "Candidate not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        resume = request.FILES.get('resume')
        if not resume:
            return Response(
                {"error": "No resume file provided"},
                status=status.HTTP_400_BAD_REQUEST
            )

        candidate.resume = resume
        candidate.save()
        return Response(
            {"message": "Resume uploaded successfully"},
            status=status.HTTP_200_OK
        )