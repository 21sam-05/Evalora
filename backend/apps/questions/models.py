from django.db import models
from pgvector.django import VectorField


class Question(models.Model):

    class Difficulty(models.TextChoices):
        EASY = "easy", "Easy"
        MEDIUM = "medium", "Medium"
        HARD = "hard", "Hard"

    text = models.TextField(unique=True)

    reference_answer = models.TextField()

    topic = models.CharField(
        max_length=100,
        db_index=True,
    )

    difficulty = models.CharField(
        max_length=10,
        choices=Difficulty.choices,
        default=Difficulty.MEDIUM,
    )

    tags = models.JSONField(default=list)

    embedding = VectorField(
        dimensions=384,
        null=True,
        blank=True,
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    def __str__(self):
        return self.text[:80]
    tags=models.JSONField(default=list)
