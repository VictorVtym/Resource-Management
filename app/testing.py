from uuid import uuid4 # позволяет генерировать уникальные id
from datetime import date
import random

from enum import Enum
from pydantic import BaseModel, Field, field_validator
import re



data = {'kpi_rows':
    [{'employee_id': '617f0bef-686c-4b4e-b354-8802b9a90bf0',
        'full_name': 'Olga',
        'status': 'stajer',
        'sales_plan': 50000,
        'sales_fact': 34645,
        'percent_sales': 69.3,
        'employee_sales_bonus': 0,
        'hours_plan': 5,
        'hours_fact': 2,
        'differ_hours': -1,
        'employee_hours_bonus': 7000,
        'base_salary': 30000,
        'bonus_salary': 7000,
        'total_salary': 3700
    },
    {'employee_id': '65c36b65-962b-4dae-b691-a351bf5e5b81',
        'full_name': 'Angelina',
        'status': 'manager',
        'sales_plan': 100000,
        'sales_fact': 64116,
        'percent_sales': 64.1,
        'employee_sales_bonus': 0,
        'hours_plan': 6,
        'hours_fact': 4,
        'differ_hours': -2,
        'employee_hours_bonus': 4000,
        'base_salary': 50000,
        'bonus_salary': 4000,
        'total_salary': 54000
    },
    {'employee_id': '65c36b65-962b-4dae-b691-a351bf5e5b81',
        'full_name': 'Svetlana',
        'status': 'manager',
        'sales_plan': 100000,
        'sales_fact': 64116,
        'percent_sales': 110,
        'employee_sales_bonus': 0,
        'hours_plan': 6,
        'hours_fact': 8,
        'differ_hours': -2,
        'employee_hours_bonus': 4000,
        'base_salary': 50000,
        'bonus_salary': 4000,
        'total_salary': 54000
    },
    {'employee_id': '65c36b65-962b-4dae-b691-a351bf5e5b81',
        'full_name': 'Eva',
        'status': 'manager',
        'sales_plan': 100000,
        'sales_fact': 64116,
        'percent_sales': 115,
        'employee_sales_bonus': 0,
        'hours_plan': 6,
        'hours_fact': 7,
        'differ_hours': -2,
        'employee_hours_bonus': 4000,
        'base_salary': 50000,
        'bonus_salary': 4000,
        'total_salary': 54000
    },
    {
        'employee_id': 'fc3e69a9-18ee-4d3c-9f36-1c0ad410b96d',
        'full_name': 'Maria',
        'status': 'stajer',
        'sales_plan': 50000,
        'sales_fact': 49150,
        'percent_sales': 101,
        'employee_sales_bonus': 10000,
        'hours_plan': 5,
        'hours_fact': 1,
        'differ_hours': 0,
        'employee_hours_bonus': 10000,
        'base_salary': 30000,
        'bonus_salary': 20000,
        'total_salary': 50000
    }],
    'total_company_plan': 200000,
    'total_company_fact': 147911,
    'total_company_percent': 74.0,
    'company_sales_bonus': 0
    }

ACHIEVEMENTS_DB: dict = {}

def get_employee_rating(data):
    top_sales = sorted(
    [item for item in data['kpi_rows'] if item['percent_sales'] >= 100],
    key=lambda x: x['percent_sales'],
    reverse=True
    )

    top_sales_rating = []
    for item in top_sales:
        top_sales_rating.append(item['full_name'])
        if len(top_sales_rating) == 2:
            break

    low_sales = sorted(
        [item for item in data['kpi_rows'] if item['percent_sales'] < 100],
        key=lambda x: x['percent_sales']
    )

    low_sales_rating = []
    for item in low_sales:
        low_sales_rating.append(item['full_name'])
        if len(low_sales_rating) == 2:
            break

    top_hours = sorted(
        [item for item in data['kpi_rows'] if item['hours_fact'] >= item['hours_plan']],
        key=lambda x: x['hours_fact'],
        reverse=True
    )
    
    top_hours_rating = []
    for item in top_hours:
        top_hours_rating.append(item['full_name'])
        if len(top_hours_rating) == 2:
            break

    low_hours = sorted(
        [item for item in data['kpi_rows'] if item['hours_fact'] < item['hours_plan']],
        key=lambda x: (x['hours_plan'] - x['hours_fact']),
        reverse=True
    )
    
    low_hours_rating = []
    for item in low_hours:
        low_hours_rating.append(item['full_name'])
        if len(low_hours_rating) == 2:
            break

    #print("Лучшие по продажам (>= 100):", top_sales_rating)
    #print("Худшие по продажам (< 100):", low_sales_rating)
    #print("Лучшие по часам:", top_hours_rating)
    #print("Худшие по часам:", low_hours_rating)

    result = {
        "top_sales": top_sales_rating,
        'low_sales': low_sales_rating,
        "top_hours": top_hours_rating,
        "low_hours": low_hours_rating,
    }

    ACHIEVEMENTS_DB.clear()
    ACHIEVEMENTS_DB.update(result)

    return result

a = get_employee_rating(data)
print(a)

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

EMPLOYEES_DB = {
    '23a62163-b994-4c0f-818c-e64ff08b89d5': EmployeeSchema(employee_id='23a62163-b994-4c0f-818c-e64ff08b89d5',
                                                           first_name='Ольга',
                                                           last_name='Ольга',
                                                           status='стажёр',
                                                           hire_date=datetime.date(2026, 12, 11),
                                                           fire_date=None,
                                                           base_salary=30000,
                                                           hours_plan=5,
                                                           sales_plan=50000
                                                           ),
    'edb0925d-6c74-4ee4-94ab-aa5a4f764207': EmployeeSchema(employee_id='edb0925d-6c74-4ee4-94ab-aa5a4f764207',
                                                           first_name='Ангелина', 
                                                           last_name='Ангелина', 
                                                           status='менеджер', 
                                                           hire_date=datetime.date(2026, 12, 11), 
                                                           fire_date=None, base_salary=50000, 
                                                           hours_plan=6, 
                                                           sales_plan=100000
                                                           ),
    '9ed9033d-51b8-4fb9-a5e2-ef9475e7a6e0': EmployeeSchema(employee_id='9ed9033d-51b8-4fb9-a5e2-ef9475e7a6e0',
                                                           first_name='Мария', 
                                                           last_name='Мария', 
                                                           status='менеджер', 
                                                           hire_date=datetime.date(2026, 12, 11), 
                                                           fire_date=None, 
                                                           base_salary=50000, 
                                                           hours_plan=6, 
                                                           sales_plan=100000
                                                           )
    }

print(EMPLOYEES_DB['9ed9033d-51b8-4fb9-a5e2-ef9475e7a6e0'])