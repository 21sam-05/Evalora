from rest_framework import serializers

from .models import Question


class QuestionSearchSerializer(serializers.Serializer):

    query = serializers.CharField(
        required=False,
        default="",
        allow_blank=True,
        max_length=500,
    )

    topic = serializers.CharField(
        required=False,
        max_length=100,
    )

    difficulty = serializers.ChoiceField(
        choices=Question.Difficulty.choices,
        required=False,
    )

    limit = serializers.IntegerField(
        default=5,
        min_value=1,
        max_value=50,
    )


class QuestionSerializer(serializers.ModelSerializer):

    distance = serializers.FloatField(
        read_only=True,
    )

    class Meta:
        model = Question

        fields = [
            "id",
            "text",
            "topic",
            "difficulty",
            "tags",
            "distance",
        ]