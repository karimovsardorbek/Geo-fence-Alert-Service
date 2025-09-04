from rest_framework import serializers


# Serializer for input data when checking device location against geofences
class LocationCheckInput(serializers.Serializer):
    device_id = serializers.CharField(max_length=128)
    lat = serializers.FloatField()
    lon = serializers.FloatField()
    ts = serializers.DateTimeField(required=False)


# Serializer for output data after checking device location
class LocationCheckOutput(serializers.Serializer):
    device_id = serializers.CharField()
    inside = serializers.BooleanField()
    fence_id = serializers.IntegerField(allow_null=True)
    distance_km = serializers.FloatField(allow_null=True)
    events_published = serializers.JSONField()
    stream_ids = serializers.ListField(child=serializers.CharField())
