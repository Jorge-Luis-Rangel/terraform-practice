from django.http import HttpResponse, JsonResponse
from django.urls import path

from app.perlin import noise_png

MAX_SIZE = 1024
MAX_OCTAVES = 8


def _param(request, name, default, cast, low, high):
    try:
        value = cast(request.GET.get(name, default))
    except (TypeError, ValueError):
        value = default
    return min(max(value, low), high)


def index(request):
    """Return a Perlin noise PNG.

    Query params: width, height, scale, octaves, persistence, seed.
    Example: /?width=512&height=256&scale=80&octaves=5&seed=42
    """
    seed = request.GET.get("seed")
    try:
        seed = int(seed) if seed is not None else None
    except ValueError:
        seed = None

    png = noise_png(
        width=_param(request, "width", 256, int, 1, MAX_SIZE),
        height=_param(request, "height", 256, int, 1, MAX_SIZE),
        scale=_param(request, "scale", 64.0, float, 1.0, MAX_SIZE),
        octaves=_param(request, "octaves", 4, int, 1, MAX_OCTAVES),
        persistence=_param(request, "persistence", 0.5, float, 0.0, 1.0),
        seed=seed,
    )
    return HttpResponse(png, content_type="image/png")


def health(request):
    return JsonResponse({"message": "Hello from Django!"})


urlpatterns = [path("", index), path("health", health)]
