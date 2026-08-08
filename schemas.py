from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class BusBookings(BaseModel):
    user_id: int
    route_name: Optional[str]=None
    origin: Optional[str]=None
    destination: Optional[str]=None
    travel_date_dt: Optional[Any]=None
    seat_number: Optional[str]=None
    bus_number: Optional[str]=None
    status: Optional[str]=None
    booked_at_dt: Optional[Any]=None


class ReadBusBookings(BaseModel):
    user_id: int
    route_name: Optional[str]=None
    origin: Optional[str]=None
    destination: Optional[str]=None
    travel_date_dt: Optional[Any]=None
    seat_number: Optional[str]=None
    bus_number: Optional[str]=None
    status: Optional[str]=None
    booked_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Holidays(BaseModel):
    holiday_name: Optional[str]=None
    holiday_date_dt: Optional[Any]=None
    holiday_type: Optional[str]=None
    description: Optional[str]=None
    created_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadHolidays(BaseModel):
    holiday_name: Optional[str]=None
    holiday_date_dt: Optional[Any]=None
    holiday_type: Optional[str]=None
    description: Optional[str]=None
    created_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LeaveRequests(BaseModel):
    user_id: int
    leave_type: Optional[str]=None
    start_date_dt: Optional[Any]=None
    end_date_dt: Optional[Any]=None
    total_days: Optional[Union[int, float]]=None
    reason: Optional[str]=None
    status: Optional[str]=None
    reviewed_by: Optional[Union[int, float]]=None
    review_comment: Optional[str]=None
    applied_at_dt: Optional[Any]=None


class ReadLeaveRequests(BaseModel):
    user_id: int
    leave_type: Optional[str]=None
    start_date_dt: Optional[Any]=None
    end_date_dt: Optional[Any]=None
    total_days: Optional[Union[int, float]]=None
    reason: Optional[str]=None
    status: Optional[str]=None
    reviewed_by: Optional[Union[int, float]]=None
    review_comment: Optional[str]=None
    applied_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ManpowerAssignments(BaseModel):
    manpower_record_id: int
    user_id: int
    created_at_dt: Optional[Any]=None


class ReadManpowerAssignments(BaseModel):
    manpower_record_id: int
    user_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ManpowerRecords(BaseModel):
    department: Optional[str]=None
    required_headcount: Optional[Union[int, float]]=None
    allocated_headcount: Optional[Union[int, float]]=None
    shift_date_dt: Optional[Any]=None
    shift_type: Optional[str]=None
    status: Optional[str]=None
    created_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadManpowerRecords(BaseModel):
    department: Optional[str]=None
    required_headcount: Optional[Union[int, float]]=None
    allocated_headcount: Optional[Union[int, float]]=None
    shift_date_dt: Optional[Any]=None
    shift_type: Optional[str]=None
    status: Optional[str]=None
    created_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    full_name: Optional[str]=None
    role: Optional[str]=None
    department: Optional[str]=None
    employee_id: Optional[str]=None
    phone: Optional[str]=None
    leave_balance: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    full_name: Optional[str]=None
    role: Optional[str]=None
    department: Optional[str]=None
    employee_id: Optional[str]=None
    phone: Optional[str]=None
    leave_balance: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: int = Field(...)
    full_name: Optional[str]=None
    role: Optional[str]=None
    department: Optional[str]=None
    employee_id: Optional[str]=None
    phone: Optional[str]=None
    leave_balance: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    full_name: Optional[str]=None
    role: Optional[str]=None
    department: Optional[str]=None
    employee_id: Optional[str]=None
    phone: Optional[str]=None
    leave_balance: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBusBookings(BaseModel):
    user_id: int = Field(...)
    route_name: Optional[str]=None
    origin: Optional[str]=None
    destination: Optional[str]=None
    travel_date_dt: Optional[str]=None
    seat_number: Optional[str]=None
    bus_number: Optional[str]=None
    status: Optional[str]=None
    booked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBusBookingsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    route_name: Optional[str]=None
    origin: Optional[str]=None
    destination: Optional[str]=None
    travel_date_dt: Optional[str]=None
    seat_number: Optional[str]=None
    bus_number: Optional[str]=None
    status: Optional[str]=None
    booked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostHolidays(BaseModel):
    holiday_name: Optional[str]=None
    holiday_date_dt: Optional[str]=None
    holiday_type: Optional[str]=None
    description: Optional[str]=None
    created_by: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHolidaysId(BaseModel):
    id: str = Field(..., max_length=100)
    holiday_name: Optional[str]=None
    holiday_date_dt: Optional[str]=None
    holiday_type: Optional[str]=None
    description: Optional[str]=None
    created_by: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostManpowerAssignments(BaseModel):
    manpower_record_id: int = Field(...)
    user_id: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutManpowerAssignmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    manpower_record_id: int = Field(...)
    user_id: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostManpowerRecords(BaseModel):
    department: Optional[str]=None
    required_headcount: Optional[int]=None
    allocated_headcount: Optional[int]=None
    shift_date_dt: Optional[str]=None
    shift_type: Optional[str]=None
    status: Optional[str]=None
    created_by: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLeaveRequests(BaseModel):
    user_id: Union[int, float] = Field(...)
    leave_type: Optional[str]=None
    start_date_dt: Optional[str]=None
    end_date_dt: Optional[str]=None
    total_days: Optional[Union[int, float]]=None
    reason: Optional[str]=None
    status: Optional[str]=None
    reviewed_by: Optional[Union[int, float]]=None
    review_comment: Optional[str]=None
    applied_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutManpowerRecordsId(BaseModel):
    id: str = Field(..., max_length=100)
    department: Optional[str]=None
    required_headcount: Optional[Union[int, float]]=None
    allocated_headcount: Optional[Union[int, float]]=None
    shift_date_dt: Optional[str]=None
    shift_type: Optional[str]=None
    status: Optional[str]=None
    created_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeaveRequestsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    leave_type: Optional[str]=None
    start_date_dt: Optional[str]=None
    end_date_dt: Optional[str]=None
    total_days: Optional[int]=None
    reason: Optional[str]=None
    status: Optional[str]=None
    reviewed_by: Optional[int]=None
    review_comment: Optional[str]=None
    applied_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBusBookingsIdQueryParams(BaseModel):
    """Query parameter validation for get_bus_bookings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBusBookingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_bus_bookings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetHolidaysIdQueryParams(BaseModel):
    """Query parameter validation for get_holidays_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHolidaysIdQueryParams(BaseModel):
    """Query parameter validation for delete_holidays_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetManpowerAssignmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_manpower_assignments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteManpowerAssignmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_manpower_assignments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetManpowerRecordsIdQueryParams(BaseModel):
    """Query parameter validation for get_manpower_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLeaveRequestsIdQueryParams(BaseModel):
    """Query parameter validation for get_leave_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteManpowerRecordsIdQueryParams(BaseModel):
    """Query parameter validation for delete_manpower_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeaveRequestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_leave_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
