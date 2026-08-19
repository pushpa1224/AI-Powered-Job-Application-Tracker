from datetime import datetime

class RequestLoggerMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        current_time = datetime.now().strftime('%Y-%m-%d %I:%M %p')
        method = request.method
        path = request.path

        print("-" * 33)
        print(f"Time     : {current_time}")
        print(f"Method   : {method}")
        print(f"Path     : {path}")
        print("-" * 33)

        response = self.get_response(request)
        return response
