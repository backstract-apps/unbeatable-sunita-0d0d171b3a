from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class BusBookings(Base):
    __tablename__ = "bus_bookings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    route_name = Column(String, nullable=True)
    origin = Column(String, nullable=True)
    destination = Column(String, nullable=True)
    travel_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    seat_number = Column(String, nullable=True)
    bus_number = Column(String, nullable=True)
    status = Column(String, nullable=True)
    booked_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Holidays(Base):
    __tablename__ = "holidays"

    id = Column(Integer, primary_key=True, autoincrement=True)
    holiday_name = Column(String, nullable=True)
    holiday_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    holiday_type = Column(String, nullable=True)
    description = Column(String, nullable=True)
    created_by = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class LeaveRequests(Base):
    __tablename__ = "leave_requests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    leave_type = Column(String, nullable=True)
    start_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    end_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    total_days = Column(Integer, nullable=True)
    reason = Column(String, nullable=True)
    status = Column(String, nullable=True)
    reviewed_by = Column(Integer, nullable=True)
    review_comment = Column(String, nullable=True)
    applied_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ManpowerAssignments(Base):
    __tablename__ = "manpower_assignments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    manpower_record_id = Column(Integer)
    user_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ManpowerRecords(Base):
    __tablename__ = "manpower_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    department = Column(String, nullable=True)
    required_headcount = Column(Integer, nullable=True)
    allocated_headcount = Column(Integer, nullable=True)
    shift_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    shift_type = Column(String, nullable=True)
    status = Column(String, nullable=True)
    created_by = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserProfiles(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    full_name = Column(String, nullable=True)
    role = Column(String, nullable=True)
    department = Column(String, nullable=True)
    employee_id = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    leave_balance = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


