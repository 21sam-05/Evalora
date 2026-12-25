from pgvector.django import CosineDistance

from apps.questions.models import Question

from apps.common.embeddings.service import (
    generate_embedding,
)


def search_questions(
    query: str = "",
    topic: str | None = None,
    difficulty: str | None = None,
    limit: int = 5,
):

    questions = Question.objects.filter(
        is_active=True
    )

    if topic:
        questions = questions.filter(
            topic__iexact=topic
        )

    if difficulty:
        questions = questions.filter(
            difficulty=difficulty
        )

    if query.strip():

        query_embedding = generate_embedding(query)

        questions = questions.filter(
            embedding__isnull=False
        )

        questions = questions.annotate(
            distance=CosineDistance(
                "embedding",
                query_embedding,
            )
        ).order_by("distance", "id")

    else:
        questions = questions.order_by("id")

    return questions[:limit]

