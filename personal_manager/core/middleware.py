from django.http import HttpResponse

HEALTH_CHECK_PATH = '/healthz/'


class HealthCheckMiddleware:
    """
    Liveness probe for the deploy pipeline and the container healthcheck.

    Must stay first in MIDDLEWARE: it answers before the host validation,
    the HTTPS redirect, sessions and the login requirement, and never
    touches the database.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path == HEALTH_CHECK_PATH:
            return HttpResponse('ok', content_type='text/plain')
        return self.get_response(request)
