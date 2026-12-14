from fastapi import APIRouter, HTTPException

from app.database import SCHEDULE_DB, EMPLOYEES_DB, reset_dependent_data
from app.schemas import EmployeeScheduleSchema

router = APIRouter()


@router.post("/api/schedule")
async def save_schedule(items: list[EmployeeScheduleSchema]):
    for item in items:
        if item.employee_id not in EMPLOYEES_DB:
            raise HTTPException(
                status_code=404,
                detail=f"Сотрудник с ID {item.employee_id} не найден"
            )
        SCHEDULE_DB[item.employee_id] = item.periods
    reset_dependent_data()

    return {"status": "ok", "saved_count": len(items)}
