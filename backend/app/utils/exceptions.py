from fastapi import Request, status
from fastapi.responses import JSONResponse
import logging

logger = logging.getLogger("iiot_backend")

class EntityNotFoundException(Exception):
    def __init__(self, entity_name: str, entity_id: str):
        self.entity_name = entity_name
        self.entity_id = entity_id
        super().__init__(f"{entity_name} with ID '{entity_id}' was not found.")

class DuplicateEntityException(Exception):
    def __init__(self, entity_name: str, field_name: str, value: str):
        self.entity_name = entity_name
        self.field_name = field_name
        self.value = value
        super().__init__(f"{entity_name} with {field_name} '{value}' already exists.")

async def entity_not_found_handler(request: Request, exc: EntityNotFoundException) -> JSONResponse:
    logger.warning(f"Entity Not Found: {exc}")
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": str(exc), "error_code": "ENTITY_NOT_FOUND"}
    )

async def duplicate_entity_handler(request: Request, exc: DuplicateEntityException) -> JSONResponse:
    logger.warning(f"Duplicate Entity: {exc}")
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": str(exc), "error_code": "DUPLICATE_ENTITY"}
    )

async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.error(f"Unhandled Global Exception on {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "An internal server error occurred.",
            "error_code": "INTERNAL_SERVER_ERROR"
        }
    )
