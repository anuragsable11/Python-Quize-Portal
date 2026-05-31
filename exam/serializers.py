from rest_framework import serializers
from .models import Candidate, Question, Feedback

class CandidateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Candidate
        fields = ['id', 'name', 'email', 'college', 'score', 'passed', 'attempts']

class QuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ['id', 'text', 'option_a', 'option_b', 'option_c', 'option_d']

class ExamSubmitSerializer(serializers.Serializer):
    candidate_id = serializers.IntegerField()
    answers = serializers.DictField(child=serializers.CharField())

class FeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feedback
        fields = ['candidate', 'rating', 'comment']