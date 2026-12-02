class AppError(Exception):
    status_code = 500
    code = "internal_error"
    message = "Something went wrong."
