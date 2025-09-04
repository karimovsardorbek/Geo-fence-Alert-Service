from django.db import models


# Model representing a circular geofence area
class GeoFence(models.Model):
    name = models.CharField(max_length=128, unique=True)
    center_lat = models.FloatField()
    center_lon = models.FloatField()
    radius_km = models.FloatField()

    def __str__(self):
        return f"{self.name} ({self.radius_km}km)"


# Model representing the last known state of a device with respect to geofences
class DeviceState(models.Model):
    device_id = models.CharField(max_length=128, unique=True)
    last_inside = models.BooleanField(default=False)
    fence = models.ForeignKey(GeoFence, null=True, blank=True, on_delete=models.SET_NULL)
    last_lat = models.FloatField(null=True, blank=True)
    last_lon = models.FloatField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.device_id}: {'IN' if self.last_inside else 'OUT'} @ {self.updated_at}"
