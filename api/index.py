import sys
import os

# Ensure the root project directory is on the Python module search path
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from app import app


class VercelPathMiddleware:
    """
    WSGI middleware that fixes PATH_INFO on Vercel:
    When a catch-all rewrite to /api/index is executed, Vercel sets PATH_INFO
    to the destination '/api/index' rather than the original requested URL.
    This middleware restores the authentic user request path from REQUEST_URI,
    HTTP_X_MATCHED_PATH, or by stripping the /api/index prefix.
    """

    def __init__(self, wsgi_app):
        self.wsgi_app = wsgi_app

    def __call__(self, environ, start_response):
        # 1. Recover the original user path from Vercel / proxy headers if available
        raw_uri = (
            environ.get("HTTP_X_MATCHED_PATH")
            or environ.get("REQUEST_URI")
            or environ.get("RAW_URI")
            or ""
        )
        if raw_uri:
            path_only = raw_uri.split("?")[0]
            if path_only and not path_only.startswith("/api/index"):
                environ["PATH_INFO"] = path_only

        # 2. If PATH_INFO is still '/api/index', normalize it to root '/'
        path_info = environ.get("PATH_INFO", "")
        if path_info in ("/api/index", "/api/index/"):
            environ["PATH_INFO"] = "/"
        elif path_info.startswith("/api/index/"):
            environ["PATH_INFO"] = path_info[len("/api/index"):]

        return self.wsgi_app(environ, start_response)


# Wrap Flask application with the path-correction middleware
app.wsgi_app = VercelPathMiddleware(app.wsgi_app)
