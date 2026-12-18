from flask import current_app, g, jsonify
from werkzeug.exceptions import HTTPException


class APIError(Exception):
    def __init__(self, message: str, status_code: int, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.details = details or {}


def error_response(message: str, status_code: int, details: dict | None = None):
    return jsonify(
        error={"message": message, "details": details or {}},
        request_id=getattr(g, "request_id", "-"),
    ), status_code


def register_error_handlers(app) -> None:
    @app.errorhandler(APIError)
    def handle_api_error(error):
        return error_response(error.message, error.status_code, error.details)

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        body, status = error_response(error.name, error.code or 500)
        response = error.get_response()
        response.set_data(body.get_data())
        response.content_type = body.content_type
        return response, status

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        current_app.logger.exception("Unexpected error")
        return error_response("Internal server error", 500)
