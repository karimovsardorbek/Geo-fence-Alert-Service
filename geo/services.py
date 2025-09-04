from typing import Optional, Tuple
from django.db import transaction
from .models import GeoFence, DeviceState
from .utils import haversine_km
from .queue import publish_event


# Result object for geofence check
class CheckResult:
    def __init__(self, inside: bool, fence: Optional[GeoFence], distance_km: Optional[float]):
        self.inside = inside
        self.fence = fence
        self.distance_km = distance_km


# Find the nearest geofence and check if the point is inside any geofence
def nearest_matching_fence(lat: float, lon: float) -> CheckResult:
    nearest: Tuple[Optional[GeoFence], float] = (None, float("inf"))
    inside_any = False
    chosen = None

    # Iterate over all geofences to find the nearest and if inside any
    for fence in GeoFence.objects.all():
        d = haversine_km(lat, lon, fence.center_lat, fence.center_lon)
        if d <= fence.radius_km:
            inside_any = True
            if d < nearest[1]:
                nearest = (fence, d)
                chosen = fence
        else:
            if d < nearest[1]:
                nearest = (fence, d)

    return CheckResult(inside_any, chosen if inside_any else None, None if nearest[0] is None else nearest[1])


# Process a device location update and generate events if state changes
@transaction.atomic
def process_location(device_id: str, lat: float, lon: float, timestamp: Optional[str] = None) -> dict:
    # Lock and get or create device state
    state, _ = DeviceState.objects.select_for_update().get_or_create(device_id=device_id)
    check = nearest_matching_fence(lat, lon)

    prev_inside = state.last_inside
    prev_fence_id = state.fence_id

    new_inside = check.inside
    new_fence = check.fence

    # Update device state with new location and geofence info
    state.last_inside = new_inside
    state.fence = new_fence
    state.last_lat = lat
    state.last_lon = lon
    state.save()

    events = []
    # Generate EXIT event if device left a geofence
    if prev_inside and not new_inside:
        events.append({
            "type": "EXIT",
            "device_id": device_id,
            "from_fence_id": prev_fence_id,
            "lat": lat,
            "lon": lon,
            "ts": timestamp,
        })
    # Generate ENTER event if device entered a geofence
    elif (not prev_inside) and new_inside:
        events.append({
            "type": "ENTER",
            "device_id": device_id,
            "to_fence_id": new_fence.id if new_fence else None,
            "lat": lat,
            "lon": lon,
            "ts": timestamp,
        })
    # Generate HANDOVER event if device moved from one geofence to another
    elif prev_inside and new_inside and prev_fence_id != (new_fence.id if new_fence else None):
        events.append({
            "type": "HANDOVER",
            "device_id": device_id,
            "from_fence_id": prev_fence_id,
            "to_fence_id": new_fence.id if new_fence else None,
            "lat": lat,
            "lon": lon,
            "ts": timestamp,
        })

    stream_ids = []
    # Publish each event to the event stream
    for e in events:
        try:
            stream_ids.append(publish_event(e))
        except Exception:
            stream_ids.append("FAILED")

    # Return the result dictionary with device and event info
    return {
        "device_id": device_id,
        "inside": new_inside,
        "fence_id": new_fence.id if new_fence else None,
        "distance_km": check.distance_km,
        "events_published": events,
        "stream_ids": stream_ids,
    }