from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .serializers import (
    QuestionSearchSerializer,
    QuestionSerializer,
)

from .services import search_questions


class QuestionListView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        serializer = QuestionSearchSerializer(
            data=request.query_params
        )

        serializer.is_valid(raise_exception=True)

        questions = search_questions(
            **serializer.validated_data
        )

        response_serializer = QuestionSerializer(
            questions,
            many=True,
        )

        return Response(response_serializer.data)