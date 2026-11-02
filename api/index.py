import sys
import os
import urllib.parse

# Ensure the root project directory is on the Python module search path
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from app import app


class VercelPathMiddleware:
    """
    WSGI middleware that restores the exact requested path on Vercel.
    Vercel rewrites forward the original path via '__vercel_path=/$1'.
    This middleware extracts that path and assigns it to WSGI's PATH_INFO,
    ensuring that Flask's internal routing functions perfectly across all pages.
    """

    def __init__(self, wsgi_app):
        self.wsgi_app = wsgi_app

    def __call__(self, environ, start_response):
        qs = environ.get("QUERY_STRING", "")
        if "__vercel_path" in qs:
            parsed = urllib.parse.parse_qs(qs, keep_blank_values=True)
            target_path = parsed.pop("__vercel_path", [None])[0]
            if target_path:
                if not target_path.startswith("/"):
                    target_path = "/" + target_path
                while "//" in target_path:
                    target_path = target_path.replace("//", "/")
                environ["PATH_INFO"] = target_path

            # Reconstruct clean QUERY_STRING without internal routing parameter
            clean_params = []
            for k, vals in parsed.items():
                for v in vals:
                    clean_params.append((k, v))
            environ["QUERY_STRING"] = urllib.parse.urlencode(clean_params)

        path_info = environ.get("PATH_INFO", "")
        if path_info in ("/api/index", "/api/index/"):
            environ["PATH_INFO"] = "/"

        return self.wsgi_app(environ, start_response)


# Wrap Flask application with the path-correction middleware
app.wsgi_app = VercelPathMiddleware(app.wsgi_app)
