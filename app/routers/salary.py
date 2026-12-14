from fastapi import APIRouter, HTTPException
from fastapi.templating import Jinja2Templates

from app.database import SALARY_DB, SCHEDULE_DB, SALES_DB, get_active_employees
from app.services.salary_service import get_company_sales_bonus, get_employee_sales_bonus

# Создаём мини-приложение для раздела сотрудников
router = APIRouter()


# Эндпоинт генерации и сохранения зарплаты по нажатию кнопки «Сформировать»
@router.post("/api/salary/generate")
async def generate_salary():
    active_employees = get_active_employees()
    
    if not active_employees:
        raise HTTPException(status_code=400, detail="Нет активных сотрудников")

    # Проверяем, что для всех работающих сотрудников заполнен график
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

    # Проверяем наличие продаж для КАЖДОГО активного сотрудника
    missing_sales = [
        f"{emp.first_name} {emp.last_name}"
        for emp_id, emp in active_employees.items()
        if emp_id not in SALES_DB
    ]
    if missing_sales:
        raise HTTPException(
            status_code=400,
            detail="Сначала сформируйте продажи"
        )

    kpi_rows = []
    total_company_plan = sum(emp.sales_plan for emp in active_employees.values())
    total_company_fact = sum(SALES_DB[emp_id]["total"] for emp_id in active_employees)
    total_company_percent = round((total_company_fact / total_company_plan * 100), 1) if total_company_plan else 0
    company_sales_bonus = get_company_sales_bonus(total_company_percent)


    # Формируем список с id, ФИО, должностью и планом продаж по кажому сотруднику
    for emp_id, emp in active_employees.items():
            full_name = f"{emp.first_name} {emp.last_name}"
            sales_fact = SALES_DB[emp_id]["total"]
            percent_sales = round((sales_fact / emp.sales_plan * 100), 1) if emp.sales_plan else 0
            hours_fact = sum(SCHEDULE_DB[emp_id])
            differ_hours = hours_fact - emp.hours_plan
            employee_sales_bonus = get_employee_sales_bonus(full_name, percent_sales)
            employee_hours_bonus = 10000 + (differ_hours * 3000)
            bonus_salary = employee_sales_bonus + company_sales_bonus + employee_hours_bonus
            total_salary = emp.base_salary + employee_sales_bonus + company_sales_bonus + employee_hours_bonus
    
            kpi_rows.append({
                "employee_id": emp_id,
                "full_name": full_name,
                "status": emp.status.value,

                "sales_plan": emp.sales_plan,
                "sales_fact": sales_fact,
                "percent_sales": percent_sales,
                "employee_sales_bonus": employee_sales_bonus,

                "hours_plan": emp.hours_plan,
                "hours_fact": hours_fact,
                "differ_hours": differ_hours,
                "employee_hours_bonus": employee_hours_bonus,

                "base_salary": emp.base_salary,
                "bonus_salary": bonus_salary,
                "total_salary": total_salary,
            })

    result =  {
        "kpi_rows": kpi_rows,
        "total_company_plan": total_company_plan,
        "total_company_fact": total_company_fact,
        "total_company_percent": total_company_percent,
        "company_sales_bonus": company_sales_bonus,
    }

    print(result)

    SALARY_DB.clear()
    SALARY_DB.update(result)

    return result