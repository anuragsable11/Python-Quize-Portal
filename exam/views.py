from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.http import FileResponse
from .models import Candidate, Question
from .serializers import CandidateSerializer, QuestionSerializer, ExamSubmitSerializer
from .utils import generate_certificate   # We'll create this next
import os

class RegisterCandidateView(APIView):
    def post(self, request):
        serializer = CandidateSerializer(data=request.data)
        if serializer.is_valid():
            candidate = serializer.save()
            return Response({'candidate_id': candidate.id}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class GetQuestionsView(APIView):
    def get(self, request):
        questions = Question.objects.order_by('?')[:25]  # Random 25 questions
        serializer = QuestionSerializer(questions, many=True)
        return Response(serializer.data)

class SubmitExamView(APIView):
    def post(self, request):
        serializer = ExamSubmitSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        candidate_id = serializer.validated_data['candidate_id']
        answers = serializer.validated_data['answers']  # {question_id: chosen_option}

        try:
            candidate = Candidate.objects.get(id=candidate_id)
        except Candidate.DoesNotExist:
            return Response({'error': 'Candidate not found'}, status=404)

        # Calculate score
        score = 0
        for question_id, chosen in answers.items():
            try:
                question = Question.objects.get(id=int(question_id))
                if question.correct_option.lower() == chosen.lower():
                    score += 1
            except Question.DoesNotExist:
                continue

        candidate.score = score
        candidate.passed = score >= 20
        candidate.save()

        if candidate.passed:
            cert_path = generate_certificate(candidate)
            return Response({
                'passed': True,
                'score': score,
                'message': 'Congratulations! You passed!',
                'certificate_url': f'/api/download-certificate/{candidate.id}/'
            })
        else:
            return Response({
                'passed': False,
                'score': score,
                'message': 'Sorry, you did not qualify. Better luck next time!'
            })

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