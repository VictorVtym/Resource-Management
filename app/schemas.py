from datetime import date
from enum import Enum
from pydantic import BaseModel, Field, field_validator
import re


# 1. Ограничиваем возможные значения статуса
class EmployeeStatus(str, Enum):
    INTERN = "стажёр"
    MANAGER = "менеджер"
    LEAD_MANAGER = "ведущий менеджер"
    FIRED = "уволен"


# задаём сущность "сотрудник", где указываем все поля (переменные), которые должны должны быть у сотрудника
class EmployeeSchema(BaseModel):
    employee_id: str
    first_name: str
    last_name: str
    status: EmployeeStatus
    hire_date: date
    fire_date: date | None = None
    base_salary: int
    hours_plan: int
    sales_plan: int


# Pydantic-схема для валидации графика одного сотрудника
class EmployeeScheduleSchema(BaseModel):
    employee_id: str
    periods: list[bool] = Field(
        ...,
        min_length=10,
        max_length=10,
        description="Список из 10 булевых значений (работает/не работает)"
    )

    @field_validator("periods")
    @classmethod
    def check_at_least_one_shift(cls, value: list[bool]) -> list[bool]:
        if not any(value):
            raise ValueError("График заполнен некорректно: у каждого сотрудника должна быть хоть одна смена")
        return value


# Pydantic-схема. Здесь мы описываем те переменные, которые мы
# должны получить от сайта при заведении нового сотрудника
class EmployeeCreateSchema(BaseModel):
    # FastAPI проверит, чтобы в JSON обязательно были указанные поля
    first_name: str = Field(..., min_length=2, description="Имя сотрудника")
    last_name: str = Field(..., min_length=2, description="Фамилия сотрудника")
    status: EmployeeStatus
    fire_date: date | None = None

    # Проверяем корректность введённых данных в поля
    @field_validator("first_name", "last_name")
    @classmethod
    def validate_only_letters(cls, value: str) -> str:
        cleaned_value = value.strip()
        if len(cleaned_value) < 2:
            raise ValueError("Длина должна быть не менее 2 символов")
        if not re.fullmatch(r"[А-Яа-яЁёA-Za-z\-]+", cleaned_value):
            raise ValueError("Поле должно содержать только буквы")
        return cleaned_value

    # Проверка, чтобы нельзя было принять сотрудника со статусом "уволен" -- ВОЗМОЖНО ИЗЛИШНЯЯ ПРОВЕРКА
    @field_validator("status")
    @classmethod
    def forbid_fired_on_hire(cls, value: EmployeeStatus) -> EmployeeStatus:
        if value == EmployeeStatus.FIRED:
            raise ValueError("Нельзя принять нового сотрудника со статусом 'уволен'")
        return value


# Pydantic-схема. Здесь мы описываем те переменные, которые мы должны
# получить от сайта при редактировании данных сотрудника
class EmployeeUpdateSchema(BaseModel):
    # здесь, в отличии от EmployeeCreateSchema, обязательно указаываем, что
    # поле может быть передано или может быть не передано
    first_name: str | None = Field(None, min_length=2, description="Имя сотрудника")
    last_name: str | None = Field(None, min_length=2, description="Фамилия сотрудника")
    status: EmployeeStatus | None = None

    # Проверяем корректность введённых данных в поля
    @field_validator("first_name", "last_name")
    @classmethod
    def validate_only_letters(cls, value: str | None) -> str | None:
        if value is None:
            return value
        cleaned_value = value.strip()
        if len(cleaned_value) < 2:
            raise ValueError("Длина должна быть не менее 2 символов")
        if not re.fullmatch(r"[А-Яа-яЁёA-Za-z\-]+", cleaned_value):
            raise ValueError("Поле должно содержать только буквы")
        return cleaned_value