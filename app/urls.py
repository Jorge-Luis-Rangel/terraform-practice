import json

from django.http import HttpResponse, JsonResponse
from django.urls import path
from django.views.decorators.csrf import csrf_exempt

from app.asistente import reportes_publicos, responder
from app.city import city_png
from app.perlin import noise_png

MAX_SIZE = 1024
MAX_OCTAVES = 8


def _param(request, name, default, cast, low, high):
    try:
        value = cast(request.GET.get(name, default))
    except (TypeError, ValueError):
        value = default
    return min(max(value, low), high)


def _seed(request):
    seed = request.GET.get("seed")
    try:
        return int(seed) if seed is not None else None
    except ValueError:
        return None


def index(request):
    """Return a PNG of a city (streets and buildings) generated from Perlin noise.

    Query params: width, height, scale (size of downtown areas), seed.
    Example: /?width=768&height=512&scale=200&seed=42
    """
    png = city_png(
        width=_param(request, "width", 512, int, 64, MAX_SIZE),
        height=_param(request, "height", 512, int, 64, MAX_SIZE),
        scale=_param(request, "scale", 160.0, float, 16.0, MAX_SIZE),
        seed=_seed(request),
    )
    return HttpResponse(png, content_type="image/png")


def noise(request):
    """Return a raw Perlin noise PNG.

    Query params: width, height, scale, octaves, persistence, seed.
    Example: /noise?width=512&height=256&scale=80&octaves=5&seed=42
    """
    png = noise_png(
        width=_param(request, "width", 256, int, 1, MAX_SIZE),
        height=_param(request, "height", 256, int, 1, MAX_SIZE),
        scale=_param(request, "scale", 64.0, float, 1.0, MAX_SIZE),
        octaves=_param(request, "octaves", 4, int, 1, MAX_OCTAVES),
        persistence=_param(request, "persistence", 0.5, float, 0.0, 1.0),
        seed=_seed(request),
    )
    return HttpResponse(png, content_type="image/png")


def health(request):
    return JsonResponse({"message": "Hello from Django!"})


@csrf_exempt
def mensaje(request):
    """Mocked assistant. POST {"mensaje": "..."} -> {"texto", "escalar", "fuentes"}."""
    if request.method != "POST":
        return JsonResponse({"error": "use POST"}, status=405)
    try:
        body = json.loads(request.body or b"{}")
        text = str(body["mensaje"])
    except (ValueError, KeyError):
        return JsonResponse({"error": "mensaje requerido"}, status=400)
    return JsonResponse(responder(text))


def panel(request):
    """Operator panel: every report with citizen contact data."""
    return JsonResponse({"reportes": reportes_publicos()})


urlpatterns = [
    path("", index),
    path("noise", noise),
    path("health", health),
    path("api/mensaje", mensaje),
    path("api/panel", panel),
]
