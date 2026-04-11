from rest_framework import serializers


class AssistantHistoryMessageSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=("user", "assistant"))
    content = serializers.CharField(max_length=4000, trim_whitespace=False)


class AssistantChatRequestSerializer(serializers.Serializer):
    message = serializers.CharField(max_length=2000)
    history = AssistantHistoryMessageSerializer(many=True, required=False, default=list)
    allow_actions = serializers.BooleanField(required=False, default=False)

    def validate_message(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("message cannot be empty")
        return value
