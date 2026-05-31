from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.http import FileResponse
from .models import Candidate, Question, Feedback
from .serializers import CandidateSerializer, QuestionSerializer, ExamSubmitSerializer, FeedbackSerializer
from .utils import generate_certificate
import os

class RegisterCandidateView(APIView):
    def post(self, request):
        email = request.data.get('email')

        # Check if candidate already exists
        try:
            candidate = Candidate.objects.get(email=email)

            # Already passed → block completely
            if candidate.passed:
                return Response({
                    'error': 'certificate_exists',
                    'message': 'You have already passed and received a certificate.'
                }, status=status.HTTP_400_BAD_REQUEST)

            # Failed once → allow one retry
            if candidate.attempts >= 2:
                return Response({
                    'error': 'max_attempts',
                    'message': 'You have used all your attempts.'
                }, status=status.HTTP_400_BAD_REQUEST)

            # Failed first attempt → allow retry
            return Response({
                'candidate_id': candidate.id,
                'is_retry': True,
                'attempts_left': 2 - candidate.attempts
            }, status=status.HTTP_200_OK)

        except Candidate.DoesNotExist:
            pass

        # New candidate → register
        serializer = CandidateSerializer(data=request.data)
        if serializer.is_valid():
            candidate = serializer.save()
            return Response({
                'candidate_id': candidate.id,
                'is_retry': False,
                'attempts_left': 2
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class GetQuestionsView(APIView):
    def get(self, request):
        questions = Question.objects.order_by('?')[:25]
        serializer = QuestionSerializer(questions, many=True)
        return Response(serializer.data)


class SubmitExamView(APIView):
    def post(self, request):
        serializer = ExamSubmitSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        candidate_id = serializer.validated_data['candidate_id']
        answers = serializer.validated_data['answers']

        try:
            candidate = Candidate.objects.get(id=candidate_id)
        except Candidate.DoesNotExist:
            return Response({'error': 'Candidate not found'}, status=404)

        # Calculate score
        score = 0
        for question_id, chosen in answers.items():
            try:
                question = Question.objects.get(id=int(question_id))
                if question.correct_option.strip().lower() == chosen.strip().lower():
                    score += 1
            except Question.DoesNotExist:
                continue

        candidate.score = score
        candidate.attempts += 1                      # ← increment attempts
        candidate.passed = score >= 20
        candidate.save()

        if candidate.passed:
            generate_certificate(candidate)
            return Response({
                'passed': True,
                'score': candidate.score,
                'attempts': candidate.attempts,
                'message': 'Congratulations! You passed!',
                'certificate_url': f'/api/download-certificate/{candidate.id}/'
            })
        else:
            attempts_left = max(0, 2 - candidate.attempts)
            return Response({
                'passed': False,
                'score': candidate.score,
                'attempts': candidate.attempts,
                'attempts_left': attempts_left,
                'message': 'Sorry, you did not qualify.'
            })


class SubmitFeedbackView(APIView):
    def post(self, request):
        candidate_id = request.data.get('candidate_id')
        rating = request.data.get('rating')
        comment = request.data.get('comment', '')

        try:
            candidate = Candidate.objects.get(id=candidate_id)
        except Candidate.DoesNotExist:
            return Response({'error': 'Candidate not found'}, status=404)

        # Prevent duplicate feedback
        if Feedback.objects.filter(candidate=candidate).exists():
            return Response({'message': 'Feedback already submitted'}, status=200)

        Feedback.objects.create(
            candidate=candidate,
            rating=rating,
            comment=comment
        )
        return Response({'message': 'Feedback submitted successfully'})


class DownloadCertificateView(APIView):
    def get(self, request, candidate_id):
        try:
            candidate = Candidate.objects.get(id=candidate_id, passed=True)
        except Candidate.DoesNotExist:
            return Response({'error': 'Certificate not found'}, status=404)

        cert_path = f'media/certificates/certificate_{candidate.id}.pdf'
        if os.path.exists(cert_path):
            return FileResponse(open(cert_path, 'rb'), content_type='application/pdf')
        return Response({'error': 'Certificate file missing'}, status=404)