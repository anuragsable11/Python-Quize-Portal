from django.db import models

class Candidate(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    college = models.CharField(max_length=200)
    score = models.IntegerField(default=0)
    passed = models.BooleanField(default=False)
    attempts = models.IntegerField(default=0)        # ← new
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.email})"

class Question(models.Model):
    text = models.TextField()
    option_a = models.CharField(max_length=200)
    option_b = models.CharField(max_length=200)
    option_c = models.CharField(max_length=200)
    option_d = models.CharField(max_length=200)
    correct_option = models.CharField(max_length=1)

    def __str__(self):
        return self.text[:50]

class Feedback(models.Model):                        # ← new model
    candidate = models.OneToOneField(Candidate, on_delete=models.CASCADE)
    rating = models.IntegerField()                   # 1 to 5
    comment = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback by {self.candidate.name}"