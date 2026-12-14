from fastapi import HTTPException
from datetime import date

from app.database import get_active_employees, EMPLOYEES_DB
from app.schemas import EmployeeStatus
from app.config import STATUS_HIERARCHY, STATUS_CONFIG, MAX_ACTIVE_EMPLOYEES

def check_active_employees_limit(
        detail: str = f"Нельзя оформить больше {MAX_ACTIVE_EMPLOYEES} работающих сотрудников",
        ) -> None:
    if len(get_active_employees()) >= MAX_ACTIVE_EMPLOYEES:
        raise HTTPException(status_code=400, detail=detail)


def apply_hr_changes(kpi_rows: list[dict]) -> list[str]:
    """
    Применяет повышения и понижения по итогам продаж,
    возвращает список текстовых уведомлений для блока 'Кадровые изменения'.
    """
    changes = []

    for row in kpi_rows:
        emp = EMPLOYEES_DB.get(row["employee_id"])
        if not emp or emp.status == EmployeeStatus.FIRED:
            continue

        percent_sales = row["percent_sales"]
        current_index = STATUS_HIERARCHY.index(emp.status)
        new_index = current_index

        if percent_sales < 80 and current_index > 0:
            new_index -= 1
        elif percent_sales > 120 and current_index < len(STATUS_HIERARCHY) - 1:
            new_index += 1

        if new_index == current_index:
            continue

        old_status_str = emp.status.value
        new_status = STATUS_HIERARCHY[new_index]
        conditions = STATUS_CONFIG[new_status]
        full_name = f"{emp.first_name} {emp.last_name}"

        # Обновляем данные сотрудника в EMPLOYEES_DB
        emp.status = new_status
        emp.base_salary = conditions["base_salary"]
        emp.hours_plan = conditions["hours_plan"]
        emp.sales_plan = conditions["sales_plan"]

        if new_status == EmployeeStatus.FIRED:
            emp.fire_date = date.today()
            changes.append(f"{old_status_str} {full_name} уволен(а)")
        else:
            emp.fire_date = None
            changes.append(f"{old_status_str} {full_name} переведён на должность {new_status.value}")

    return changes