from app.schemas import EmployeeStatus


MAX_ACTIVE_EMPLOYEES = 5

# 2. Задаем настройки для каждого статуса в одном месте
STATUS_CONFIG = {
    EmployeeStatus.INTERN: {"base_salary": 30000, "hours_plan": 5, "sales_plan": 50000},
    EmployeeStatus.MANAGER: {"base_salary": 50000, "hours_plan": 6, "sales_plan": 100000},
    EmployeeStatus.LEAD_MANAGER: {"base_salary": 60000, "hours_plan": 6, "sales_plan": 120000},
    EmployeeStatus.FIRED: {"base_salary": 0, "hours_plan": 0, "sales_plan": 0},
}

# Диапазоны случайных значений для расчёта продаж по статусам
SALES_RANGES = {
    EmployeeStatus.INTERN: (4000, 16000),
    EmployeeStatus.MANAGER: (10000, 26000),
    EmployeeStatus.LEAD_MANAGER: (12000, 28000),
}

STATUS_HIERARCHY = [
    EmployeeStatus.FIRED,
    EmployeeStatus.INTERN,
    EmployeeStatus.MANAGER,
    EmployeeStatus.LEAD_MANAGER,
]