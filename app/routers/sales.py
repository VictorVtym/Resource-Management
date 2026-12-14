from fastapi import APIRouter, HTTPException
import random

from app.database import SALES_DB, SCHEDULE_DB, get_active_employees
from app.config import SALES_RANGES

router = APIRouter()


@router.post("/api/sales/generate")
async def generate_sales():
    active_employees = get_active_employees()

    if not active_employees:
        raise HTTPException(status_code=400, detail="Нет активных сотрудников")

    missing_schedule = [
        f"{emp.first_name} {emp.last_name}"
        for emp_id, emp in active_employees.items()
        if emp_id not in SCHEDULE_DB
    ]
    if missing_schedule:
        raise HTTPException(
            status_code=400,
            detail=f"Сначала сформируйте график работы для: {', '.join(missing_schedule)}"
        )

    plan_rows = []
    fact_rows = []
    total_company_plan = 0
    total_company_sales = 0
    period_totals = [0] * 10

    for emp_id, emp in active_employees.items():
        full_name = f"{emp.first_name} {emp.last_name}"
        total_company_plan += emp.sales_plan

        plan_rows.append({
            "employee_id": emp_id,
            "full_name": full_name,
            "status": emp.status.value,
            "sales_plan": emp.sales_plan,
        })

        schedule_periods = SCHEDULE_DB[emp_id]
        min_val, max_val = SALES_RANGES[emp.status]
        emp_periods = []
        emp_total = 0

        for idx, is_working in enumerate(schedule_periods):
            if is_working:
                val1 = random.randint(min_val, max_val)
                val2 = random.randint(min_val, max_val)
                sale_amount = round((val1 + val2) / 2)
                emp_periods.append(sale_amount)
                emp_total += sale_amount
                period_totals[idx] += sale_amount
            else:
                emp_periods.append(None)

        SALES_DB[emp_id] = {
            "periods": emp_periods,
            "total": emp_total,
        }

        total_company_sales += emp_total
        fact_rows.append({
            "employee_id": emp_id,
            "full_name": full_name,
            "periods": emp_periods,
            "total": emp_total,
        })

    return {
        "plan_rows": plan_rows,
        "total_company_plan": total_company_plan,
        "fact_rows": fact_rows,
        "period_totals": period_totals,
        "total_company_sales": total_company_sales,
    }
