from django.contrib import admin
from .models import GeoFence, DeviceState


@admin.register(GeoFence)
class GeoFenceAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "center_lat", "center_lon", "radius_km")
    search_fields = ("name",)


@admin.register(DeviceState)
class DeviceStateAdmin(admin.ModelAdmin):
    list_display = ("device_id", "last_inside", "fence", "updated_at")
    search_fields = ("device_id",)
