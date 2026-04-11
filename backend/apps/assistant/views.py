from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.assistant.serializers import AssistantChatRequestSerializer
from apps.assistant.services import (
    AssistantConfigurationError,
    AssistantServiceError,
    build_assistant_service,
)


class AssistantChatView(APIView):
    def post(self, request):
        serializer = AssistantChatRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            service = build_assistant_service(request.user)
            payload = service.respond(**serializer.validated_data)
        except AssistantConfigurationError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        except AssistantServiceError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)

        return Response(payload)
