from sqlalchemy import Column, Integer, String, Numeric, Boolean
from database import Base

class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    email = Column(String, nullable=False, index=True, unique=True)
    department = Column(String, nullable=True, index=True)
    designation = Column(String, nullable=False)
    salary = Column(Numeric(12, 2), nullable=False)
    is_active = Column(Boolean, nullable=True, default=True)