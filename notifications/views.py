from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Notification
from .serializers import NotificationSerializer


class NotificationListView(APIView):
    """
    GET /api/notifications/  → fetch all notifications
    """
    def get(self, request):
        notifications = Notification.objects.all().order_by('-created_at')
        serializer = NotificationSerializer(notifications, many=True)
        return Response(serializer.data)


class NotificationDetailView(APIView):
    """
    PATCH /api/notifications/<id>/  → mark as read or unread
    """
    def patch(self, request, pk):
        try:
            notification = Notification.objects.get(id=pk)
        except Notification.DoesNotExist:
            return Response(
                {"error": "Notification not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        is_read = request.data.get('is_read')
        if is_read is not None:
            notification.is_read = is_read
            notification.save()
            return Response(NotificationSerializer(notification).data)

        return Response(
            {"error": "Provide is_read field"},
            status=status.HTTP_400_BAD_REQUEST
        )


@login_required(login_url='/login/')
def notifications_page(request):
    notifications = Notification.objects.all().order_by('-created_at')
    return render(request, 'notifications.html', {'notifications': notifications})

class CandidateSummaryView(APIView):
    """
    GET /api/jobs/<job_id>/candidates/<candidate_id>/summary/
    → AI generated candidate summary
    """
    def get(self, request, job_id, candidate_id):
        try:
            candidate = Candidate.objects.get(id=candidate_id, job_id=job_id)
        except Candidate.DoesNotExist:
            return Response(
                {"error": "Candidate not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        import anthropic
        client = anthropic.Anthropic(api_key="your-api-key-here")

        prompt = f"""
        Analyze this job candidate and give a brief 3-line summary:

        Name: {candidate.name}
        Applied for: {candidate.job.title}
        Required Skills: {candidate.job.required_skills}
        Candidate Skills: {candidate.skills}
        Match Score: {candidate.score}%

        Give a professional summary of this candidate in 3 lines.
        """

        message = client.messages.create(
            model="claude-opus-4-20250514",
            max_tokens=200,
            messages=[{"role": "user", "content": prompt}]
        )

        return Response({
            "candidate": candidate.name,
            "score": candidate.score,
            "summary": message.content[0].text
        })