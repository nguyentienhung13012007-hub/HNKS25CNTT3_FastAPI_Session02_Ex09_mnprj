from fastapi import FastAPI, Request, status, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

app = FastAPI()

tickets_db = [
    {"id": 1, "movie_name": "Doctor Strange 3", "room_code": "IMAX-01", "quantity": 2, "status": "confirmed", "created_at": "2026-07-01T19:00:00Z"},
    {"id": 2, "movie_name": "Avatar 3", "room_code": "PREMIUM-02", "quantity": 1, "status": "confirmed", "created_at": "2026-07-01T20:15:00Z"}
]




class NewTicket(BaseModel):
    movie_name: str = Field(min_length=1)
    room_code: str = Field(min_length=1)
    quantity: int = Field(gt=0, lt=10)
    status: str
    created_at: datetime
class BaseResponse(BaseModel):
    status_code: int
    message: str
    data: Optional[Any] = None
    errors: Optional[Any] = None
    timestamp: str
    path: str



def create_response(
    req: Request,
    status_code: int,
    message: str,
    data=None,
    errors=None
):
    return BaseResponse(
        status_code=status_code,
        message=message,
        data=data,
        errors=errors,
        timestamp=datetime.now().isoformat(),
        path=req.url.path
    )



@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):
    response = create_response(
        request,
        exc.status_code,
        "Failed!",
        errors=exc.detail
    )

    return JSONResponse(
        content=response.model_dump(),
        status_code=exc.status_code
    )


@app.exception_handler(RequestValidationError)
def validation_exception_handler(request: Request, exc: RequestValidationError):
    response = create_response(
        request,
        status.HTTP_422_UNPROCESSABLE_ENTITY,
        "Validation Failed!",
        errors=exc.errors()
    )

    return JSONResponse(
        content=response.model_dump(),
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY
    )


@app.exception_handler(Exception)
def global_exception_handler(request: Request, exc: Exception):
    response = create_response(
        request,
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        "Server Error!",
        errors=str(exc)
    )

    return JSONResponse(
        content=response.model_dump(),
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
    )



@app.get("/tickets")
def get_ticket(request: Request):
    return create_response(
        request,
        status.HTTP_200_OK,
        "Lấy danh sách vé thành công!",
        tickets_db
    )



@app.post("/tickets")
def post_ticket(request: Request, ticket: NewTicket):

    for item in tickets_db:
        if (
            item["movie_name"] == ticket.movie_name
            and
            item["room_code"] == ticket.room_code
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Vé xem phim tại phòng chiếu này đã được đặt!"
            )

    new_ticket = {
        "id": len(tickets_db) + 1,
        "movie_name": ticket.movie_name,
        "room_code": ticket.room_code,
        "quantity": ticket.quantity,
        "status": ticket.status,
        "created_at": ticket.created_at.isoformat()
    }

    tickets_db.append(new_ticket)

    return create_response(
        request,
        status.HTTP_201_CREATED,
        "Đặt vé thành công!",
        new_ticket
    )



@app.delete("/tickets/{ticket_id}")
def delete_ticket(ticket_id: int, request: Request):

    for item in tickets_db:
        if item["id"] == ticket_id:
            tickets_db.remove(item)

            return create_response(
                request,
                status.HTTP_200_OK,
                "Hủy vé thành công!"
            )

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Không tìm thấy vé."
    )