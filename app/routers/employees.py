from fastapi import APIRouter, HTTPException
from uuid import uuid4 # позволяет генерировать уникальные id
from datetime import date
from fastapi.templating import Jinja2Templates

from app.database import EMPLOYEES_DB, SCHEDULE_DB, reset_dependent_data
from app.services.employee_service import check_active_employees_limit
from app.config import STATUS_CONFIG
from app.schemas import EmployeeCreateSchema, EmployeeSchema, EmployeeStatus, EmployeeUpdateSchema

# Создаём мини-приложение для раздела сотрудников
router = APIRouter()
templates = Jinja2Templates(directory="app/templates")  # <-- Эту строчку нужно добавить сюда

# Дополнительный API-эндпоинт для получения списка сотрудников в формате JSON.
# Эта фнукция нужна для передачи информации JS
# В проекте его вызывает JavaScript-функция loadEmployees() сразу после того, как вы нажали кнопку «Добавить»
@router.get("/api/employees")
async def get_employees():
    return EMPLOYEES_DB


# 2. Принимаем Payload (передаем схему в аргументы функции)
@router.post("/employees")
async def create_employee(employee: EmployeeCreateSchema) -> EmployeeSchema:
    check_active_employees_limit()

    # Достаем параметры по ключу статуса
    conditions = STATUS_CONFIG[employee.status]
    emp_id = str(uuid4())

    new_employee = EmployeeSchema(
        employee_id=emp_id,
        first_name=employee.first_name,
        last_name=employee.last_name,
        status=employee.status.value,
        hire_date=str(date.today()),
        fire_date=None,
        base_salary=conditions["base_salary"],
        hours_plan=conditions["hours_plan"],
        sales_plan=conditions["sales_plan"]
    )

    # Сохраняем в словарь по ключу id
    EMPLOYEES_DB[emp_id] = new_employee
    reset_dependent_data() # Сбрасываем продажи, зарплату и достижения

    return new_employee


@router.patch("/employees/{employee_id}", response_model=EmployeeSchema)
async def update_employee(employee_id: str, employee: EmployeeUpdateSchema):
    if employee_id not in EMPLOYEES_DB:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")

    stored_employee = EMPLOYEES_DB[employee_id]

    # Если сотрудник был уволен, а его пытаются вернуть в штат — проверяем лимит
    if (
        employee.status is not None
        and stored_employee.status == EmployeeStatus.FIRED
        and employee.status != EmployeeStatus.FIRED
    ):
        check_active_employees_limit()

    # 2. Обновляем имя и фамилию, если они переданы
    if employee.first_name is not None:
        stored_employee.first_name = employee.first_name
    if employee.last_name is not None:
        stored_employee.last_name = employee.last_name

    # 3. Обновляем статус и пересчитываем зарплату и норму часов
    if employee.status is not None:
        stored_employee.status = employee.status
        conditions = STATUS_CONFIG[employee.status]
        stored_employee.base_salary = conditions["base_salary"]
        stored_employee.hours_plan = conditions["hours_plan"]
        stored_employee.sales_plan = conditions["sales_plan"]

        # Если статус стал "уволен" — ставим сегодняшнюю дату, иначе сбрасываем
        if employee.status == EmployeeStatus.FIRED:
            stored_employee.fire_date = date.today()
        else:
            stored_employee.fire_date = None

    reset_dependent_data() # Сбрасываем продажи, зарплату и достижения

    return stored_employee


@router.delete("/employees/{employee_id}", response_model=EmployeeSchema)
async def delete_employee(employee_id: str):
    if employee_id not in EMPLOYEES_DB:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")

    deleted_employee = EMPLOYEES_DB.pop(employee_id)
    SCHEDULE_DB.pop(employee_id, None) # Удаляем его из графика
    reset_dependent_data() # Сбрасываем продажи, зарплату и достижения

    return deleted_employee