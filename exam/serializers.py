from rest_framework import serializers
from .models import Candidate, Question

class CandidateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Candidate
        fields = ['id', 'name', 'email', 'college', 'score', 'passed']

class QuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        # Do NOT expose correct_option to frontend
        fields = ['id', 'text', 'option_a', 'option_b', 'option_c', 'option_d']

class ExamSubmitSerializer(serializers.Serializer):
    candidate_id = serializers.IntegerField()
    answers = serializers.DictField(
        child=serializers.CharField()
    )
    # answers format: { "question_id": "a", "question_id": "b", ... }