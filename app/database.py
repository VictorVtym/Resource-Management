from app.schemas import EmployeeSchema, EmployeeStatus

# Временное хранилище сотрудников (словарь: {id: данные_сотрудника})
EMPLOYEES_DB: dict[str, dict] = {}

# Временное хранилище графика: {employee_id: [True, False, ... (10 элементов)]}
SCHEDULE_DB: dict[str, list[bool]] = {}

# Временное хранилище итоговых продаж и детализации по периодам
# Формат: {emp_id: {"periods": [int | None, ...], "total": int}}
SALES_DB: dict[str, dict] = {}

SALARY_DB: dict = {}

ACHIEVEMENTS_DB: dict = {}


def get_active_employees(
        db: dict[str, EmployeeSchema] = EMPLOYEES_DB,
        ) -> dict[str, EmployeeSchema]:
    return {
        emp_id: emp
        for emp_id, emp in db.items()
        if emp.status != EmployeeStatus.FIRED
    }


def reset_dependent_data(clear_schedule: bool = False) -> None:
    if clear_schedule:
        SCHEDULE_DB.clear()
    SALES_DB.clear()
    SALARY_DB.clear()
    ACHIEVEMENTS_DB.clear()