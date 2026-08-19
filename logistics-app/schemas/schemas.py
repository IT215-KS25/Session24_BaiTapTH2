from typing import Optional

from pydantic import BaseModel, Field


class AssignOrderRequest(BaseModel):
    order_id: str = Field(..., min_length=1, examples=["ORD-1001"])
    driver_id: str = Field(..., min_length=1, examples=["DRV-207"])


class UpdateOrderStatusRequest(BaseModel):
    order_id: str = Field(..., min_length=1, examples=["ORD-1001"])
    status: str = Field(
        ..., min_length=1, examples=["PICKING_UP", "DELIVERED", "IN_TRANSIT"]
    )


class OrderActionResponse(BaseModel):
    status: str
    order_id: str
    detail: str
    performed_by_role: Optional[str] = None


class OrderTrackResponse(BaseModel):
    order_id: str
    current_status: str
    performed_by_role: Optional[str] = None
