from fastapi import FastAPI, HTTPException, Request, status
from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime, timezone

app = FastAPI()

orders_db = [
    {"id": 1, "customer_name": "Nguyen Van A", "status": "PENDING"},
    {"id": 2, "customer_name": "Tran Thi B", "status": "SHIPPING"}
]

class StatusUpdate(BaseModel):
    status: str

class APIResponse(BaseModel):
    statusCode : int
    message: str
    data: Optional[Any]
    error: Optional[str]
    timestamp: str
    path: str


def succes_annoucement (statusCode: int, message: str, data: Any, request: Request):
    return APIResponse (
        statusCode= statusCode,
        message= message,
        data= data,
        error= None,
        timestamp= datetime.now(timezone.utc).isoformat(),
        path= request.url.path
    )

def fail_announcement (statusCode: int, message: str, error: str, request: Request):
    raise HTTPException (
        status_code= statusCode,
        detail= {
            "status_code": statusCode,
            "message": message,
            "data": None,
            "error": error,
            "time_stamp": datetime.now(timezone.utc).isoformat(),
            "path": request.url.path
        }
    )


@app.get("/orders/{order_id}")
def get_order(order_id: int, request: Request):
    curr_order = next((o for o in orders_db if o["id"] == order_id), None)
    if not curr_order:
        return fail_announcement(status.HTTP_404_NOT_FOUND, "ID không tồn tại!", "ORDER NOT FOUND", request)
    return succes_annoucement (status.HTTP_200_OK, "Lấy đơn hàng thành công!", curr_order, request)


@app.put("/orders/{order_id}/status")
def update_order_status(order_id: int, data: StatusUpdate, request: Request):
    order = next((o for o in orders_db if o["id"] == order_id), None)
    if not order:
        return fail_announcement(status.HTTP_404_NOT_FOUND, "ID không tồn tại!", "ORDER NOT FOUND", request)
        
    if order:
        new_status = data.status.upper()
        if new_status not in ["PENDING", "SHIPPING", "DELIVERED"]:
            return fail_announcement(status.HTTP_422_UNPROCESSABLE_CONTENT, "Trạng thái không hợp lệ", "INVALID STATUS", request)
        order['status'] = new_status
    return succes_annoucement (status.HTTP_200_OK, "Cập nhật đơn hàng thành công!", order, request)