Geo-fence Alert Service (Django + DRF + Redis Streams)

Quick start:
1. Copy .env.example to .env and set values.
2. Build and run:
   docker compose up --build -d
3. Seed a fence via Django shell or admin.
4. POST to /api/location-check with JSON: {device_id, lat, lon, ts?}

Notes:
- This is a minimal prototype based on instructions. For production, add auth, logging, and retries.
