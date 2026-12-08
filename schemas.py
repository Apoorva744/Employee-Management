from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional

# What React sends on POST
class EmployeeCreate(BaseModel):
    name: str
    email: EmailStr
    department: Optional[str] = None
    designation: str
    salary: float
    is_active: bool = True

# What the API sends back (adds the id)
class EmployeeResponse(EmployeeCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)

# What React sends on PUT: every field optional, so you can change just one
class EmployeeUpdate(EmployeeCreate):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    department: Optional[str] = None
    designation: Optional[str] = None
    salary: Optional[float] = None
    is_active: Optional[bool] = None

# What GET /employees sends back (the page plus totals)
class EmployeeListResponse(BaseModel):
    items: list[EmployeeResponse]
    total: int
    page: int
    limit: int
    pages: int