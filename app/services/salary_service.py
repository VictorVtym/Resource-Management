from fastapi import HTTPException

from app.database import ACHIEVEMENTS_DB

def get_employee_sales_bonus(full_name: str, percent_sales: float) -> int:
    if percent_sales < 80:
        return 0
    elif percent_sales < 90:
        return 8000
    elif percent_sales < 97:
        return 9000
    elif percent_sales < 110:
        return 10000
    elif percent_sales < 130:
        return 11000
    elif percent_sales >= 130:
        return 12000
    else:
        raise HTTPException(
            status_code=400,
            detail=f"Неверное значение процента продаж по сотруднику {full_name}"
        )


def get_company_sales_bonus(total_percent: float) -> int:
    if total_percent < 85:
        return 0
    elif total_percent < 97:
        return 4000
    elif total_percent < 103:
        return 5000
    elif total_percent < 110:
        return 6000
    elif total_percent >= 110:
        return 7000
    else:
        raise HTTPException(
            status_code=400,
            detail="Неверное значение процента продаж по компании"
        )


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

    result = {
        "top_sales": top_sales_rating,
        'low_sales': low_sales_rating,
        "top_hours": top_hours_rating,
        "low_hours": low_hours_rating,
    }

    ACHIEVEMENTS_DB.clear()
    ACHIEVEMENTS_DB.update(result)

    return result