from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import LocationCheckInput, LocationCheckOutput
from .services import process_location


# API endpoint for checking device location against geofences
class LocationCheckView(APIView):
    def post(self, request):
        # Validate input data using serializer
        s = LocationCheckInput(data=request.data)
        s.is_valid(raise_exception=True)
        data = s.validated_data
        # Process the location and get result
        result = process_location(
            device_id=data["device_id"],
            lat=data["lat"],
            lon=data["lon"],
            timestamp=data.get("ts"),
        )
        return Response(LocationCheckOutput(result).data, status=status.HTTP_200_OK)
