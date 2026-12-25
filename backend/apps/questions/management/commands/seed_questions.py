import json
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.questions.models import Question

from apps.common.embeddings.service import (
    generate_embeddings,
)


class Command(BaseCommand):

    help = "Seed interview questions with embeddings."

    def handle(self, *args, **options):

        file_path = (
            Path(__file__).resolve().parents[2]
            / "data"
            / "questions.json"
        )

        questions = json.loads(
            file_path.read_text(encoding="utf-8")
        )

        texts = [
            question["text"]
            for question in questions
        ]

        embeddings = generate_embeddings(texts)

        created_count = 0
        updated_count = 0

        with transaction.atomic():

            for data, embedding in zip(
                questions, embeddings
            ):

                _, created = Question.objects.update_or_create(
                    text=data["text"],
                    defaults={
                        "reference_answer": data["reference_answer"],
                        "topic": data["topic"],
                        "difficulty": data["difficulty"],
                        "tags": data["tags"],
                        "embedding": embedding,
                    },
                )

                if created:
                    created_count += 1
                else:
                    updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Created: {created_count}, "
                f"Updated: {updated_count}"
            )
        )