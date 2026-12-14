from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.staticfiles import StaticFiles
from app.routers import pages, employees, schedule, sales, salary, achievements


app = FastAPI(title="HiTech-Club HR & Sales")

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(pages.router)
app.include_router(employees.router)
app.include_router(schedule.router)
app.include_router(sales.router)
app.include_router(salary.router)
app.include_router(achievements.router)
