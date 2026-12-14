from fastapi import APIRouter, HTTPException

from app.database import ACHIEVEMENTS_DB, SALARY_DB, SCHEDULE_DB, SALES_DB
from app.services.salary_service import get_employee_rating
from app.services.employee_service import apply_hr_changes

# Создаём мини-приложение для раздела сотрудников
router = APIRouter()
#templates = Jinja2Templates(directory="app/templates")  # <-- Эту строчку нужно добавить сюда


@router.post("/api/achievements/generate")
async def generate_achievements():
    if not SALARY_DB or "kpi_rows" not in SALARY_DB:
        raise HTTPException(
            status_code=400,
            detail="Сначала сформируйте расчёт заработной платы"
        )

    # 1. Считаем рейтинг достижений по итогам зарплатного расчёта
    rating_result = get_employee_rating(SALARY_DB)

    # 2. Применяем кадровые изменения (меняем должности/увольняем в EMPLOYEES_DB)
    hr_changes = apply_hr_changes(SALARY_DB["kpi_rows"])
    rating_result["hr_changes"] = hr_changes

    # 3. Сохраняем достижения и кадровые изменения для отображения на странице
    ACHIEVEMENTS_DB.clear()
    ACHIEVEMENTS_DB.update(rating_result)

    # 4. Закрываем период: очищаем таблицы графика, продаж и зарплаты
    SCHEDULE_DB.clear()
    SALES_DB.clear()
    SALARY_DB.clear()

    return rating_result