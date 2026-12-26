class AppError(Exception):
    status_code = 400

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class ProductNotFoundError(AppError):
    status_code = 404


class CustomerNotFoundError(AppError):
    status_code = 404


class OrderNotFoundError(AppError):
    status_code = 404


class InsufficientStockError(AppError):
    status_code = 409


class InvalidOrderStatusError(AppError):
    status_code = 409


class ConflictError(AppError):
    status_code = 409


class InvalidDataError(AppError):
    status_code = 400


class NoDataError(AppError):
    status_code = 404
