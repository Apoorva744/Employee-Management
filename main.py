import math
from typing import Optional

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import or_
from sqlalchemy.orm import Session
import os
from database import engine, Base, SessionLocal
import models, schemas

# Create the tables that don't exist yet
Base.metadata.create_all(bind=engine)

app = FastAPI()

# Let the React app (a different port) call this API
origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# One database session per request, always closed afterwards
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------- CREATE ----------
@app.post("/employees", response_model=schemas.EmployeeResponse, status_code=201)
def create_employee(employee: schemas.EmployeeCreate, db: Session = Depends(get_db)):
    existing = db.query(models.Employee).filter(models.Employee.email == employee.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_employee = models.Employee(**employee.model_dump())
    db.add(new_employee)
    db.commit()
    db.refresh(new_employee)
    return new_employee


# ---------- READ ALL (pagination + search) ----------
@app.get("/employees", response_model=schemas.EmployeeListResponse)
def get_employees(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    search: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = db.query(models.Employee)

    # 1. Search first (name, email or department contains the text)
    if search:
        query = query.filter(
            or_(
                models.Employee.name.ilike(f"%{search}%"),
                models.Employee.email.ilike(f"%{search}%"),
                models.Employee.department.ilike(f"%{search}%"),
            )
        )

    # 2. Count AFTER filtering, BEFORE offset/limit
    total = query.count()

    # 3. Paginate (always sorted, so pages stay stable)
    items = (
        query.order_by(models.Employee.id)
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    return {
        "items": items,
        "total": total,
        "page": page,
        "limit": limit,
        "pages": math.ceil(total / limit),
    }


# ---------- READ ONE ----------
@app.get("/employees/{employee_id}", response_model=schemas.EmployeeResponse)
def get_employee(employee_id: int, db: Session = Depends(get_db)):
    employee = db.query(models.Employee).filter(models.Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


# ---------- UPDATE ----------
@app.put("/employees/{employee_id}", response_model=schemas.EmployeeResponse)
def update_employee(employee_id: int, employee: schemas.EmployeeUpdate, db: Session = Depends(get_db)):
    db_employee = db.query(models.Employee).filter(models.Employee.id == employee_id).first()
    if not db_employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    # Only the fields React actually sent
    update_data = employee.model_dump(exclude_unset=True)

    # Required columns can't be set to null
    for field in ("name", "email", "designation", "salary"):
        if field in update_data and update_data[field] is None:
            raise HTTPException(status_code=422, detail=f"{field} cannot be null")

    # New email must not belong to someone else
    if "email" in update_data:
        clash = (
            db.query(models.Employee)
            .filter(models.Employee.email == update_data["email"], models.Employee.id != employee_id)
            .first()
        )
        if clash:
            raise HTTPException(status_code=400, detail="Email already registered")

    for field, value in update_data.items():
        setattr(db_employee, field, value)

    db.commit()
    db.refresh(db_employee)
    return db_employee


# ---------- DELETE ----------
@app.delete("/employees/{employee_id}")
def delete_employee(employee_id: int, db: Session = Depends(get_db)):
    db_employee = db.query(models.Employee).filter(models.Employee.id == employee_id).first()
    if not db_employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    db.delete(db_employee)
    db.commit()
    return {"message": f"Employee {employee_id} deleted"}