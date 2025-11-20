from rest_framework import serializers

class QuerySerializer(serializers.Serializer):
    query = serializers.CharField()

# We will return JSON directly; these serializers are small helpers if you want validation.
