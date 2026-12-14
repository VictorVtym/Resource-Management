from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.database import (
    EMPLOYEES_DB,
    SCHEDULE_DB,
    SALES_DB,
    SALARY_DB,
    ACHIEVEMENTS_DB,
    get_active_employees,
)

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
async def employees(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="employees.html",
        context={"employees": EMPLOYEES_DB}
    )


@router.get("/schedule", response_class=HTMLResponse)
async def schedule_page(request: Request):
    active_employees = get_active_employees()
    return templates.TemplateResponse(
        request=request,
        name="schedule.html",
        context={
            "employees": active_employees,
            "schedule": SCHEDULE_DB
        }
    )


@router.get("/sales", response_class=HTMLResponse)
async def sales_page(request: Request):
    active_employees = get_active_employees()
    total_plan = sum(emp.sales_plan for emp in active_employees.values())
    company_sales = sum(
        SALES_DB[emp_id]["total"]
        for emp_id in active_employees
        if emp_id in SALES_DB
    )

    period_totals = [0] * 10
    for emp_id in active_employees:
        if emp_id in SALES_DB:
            for i, val in enumerate(SALES_DB[emp_id]["periods"]):
                if val is not None:
                    period_totals[i] += val

    return templates.TemplateResponse(
        request=request,
        name="sales.html",
        context={
            "employees": active_employees,
            "sales": SALES_DB,
            "total_plan": total_plan,
            "company_sales": company_sales,
            "period_totals": period_totals,
        }
    )


@router.get("/salary", response_class=HTMLResponse)
async def salary_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="salary.html",
        context={"salary_data": SALARY_DB}
    )


@router.get("/achievements", response_class=HTMLResponse)
async def achievements_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="achievements.html",
        context={"achievements": ACHIEVEMENTS_DB}
    )
