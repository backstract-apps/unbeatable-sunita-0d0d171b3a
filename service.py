from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJycnJ0cmF2ZWxzLm5nbEBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICI1OGVkY2ViMDMwNDU0OTY5ODZiMjYyOTEwZTUyNmRlNyIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJSUlJUUkFWRUxTIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzg2NzkxODExLCAiZXhwaXJ5X3RpbWUiOiAxNzg2NzkxODExfcj-ioGnGfzt8uaQaaH1V4ge6B8wkirYeQxIimd9yC5HOcm2JI0caUJwIHIq2aPvzfarc-JHfXHMAAmZYGpboQg",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_ce1b091452174883837070afeff29af7",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """c6VBytUXyfiMdPxGaFfr3Bvqv1rfOsOV-E45mD0zPG4="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """c6VBytUXyfiMdPxGaFfr3Bvqv1rfOsOV-E45mD0zPG4="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_manpower_assignments(
    request: Request,
    db: Session,
):

    query = db.query(models.ManpowerAssignments)

    manpower_assignments_all = query.all()
    manpower_assignments_all = (
        [new_data.to_dict() for new_data in manpower_assignments_all]
        if manpower_assignments_all
        else manpower_assignments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"manpower_assignments_all": manpower_assignments_all},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    role: str = raw_data.role
    department: str = raw_data.department
    employee_id: str = raw_data.employee_id
    phone: str = raw_data.phone
    leave_balance: Union[int, float] = raw_data.leave_balance
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "role": role,
        "phone": phone,
        "user_id": user_id,
        "full_name": full_name,
        "department": department,
        "employee_id": employee_id,
        "created_at_dt": created_at_dt,
        "leave_balance": leave_balance,
        "updated_at_dt": updated_at_dt,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    role: str = raw_data.role
    department: str = raw_data.department
    employee_id: str = raw_data.employee_id
    phone: str = raw_data.phone
    leave_balance: Union[int, float] = raw_data.leave_balance
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "phone": phone,
            "user_id": user_id,
            "full_name": full_name,
            "department": department,
            "employee_id": employee_id,
            "created_at_dt": created_at_dt,
            "leave_balance": leave_balance,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_bus_bookings(
    request: Request,
    db: Session,
):

    query = db.query(models.BusBookings)

    bus_bookings_all = query.all()
    bus_bookings_all = (
        [new_data.to_dict() for new_data in bus_bookings_all]
        if bus_bookings_all
        else bus_bookings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bus_bookings_all": bus_bookings_all},
    }
    return res


async def get_bus_bookings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BusBookings)
    query = query.filter(and_(models.BusBookings.id == id))

    bus_bookings_one = query.first()

    bus_bookings_one = (
        (
            bus_bookings_one.to_dict()
            if hasattr(bus_bookings_one, "to_dict")
            else vars(bus_bookings_one)
        )
        if bus_bookings_one
        else bus_bookings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bus_bookings_one": bus_bookings_one},
    }
    return res


async def post_bus_bookings(
    request: Request,
    db: Session,
    raw_data: schemas.PostBusBookings,
):
    user_id: Union[int, float] = raw_data.user_id
    route_name: str = raw_data.route_name
    origin: str = raw_data.origin
    destination: str = raw_data.destination
    travel_date_dt: str = convert_to_datetime(raw_data.travel_date_dt)
    seat_number: str = raw_data.seat_number
    bus_number: str = raw_data.bus_number
    status: str = raw_data.status
    booked_at_dt: str = convert_to_datetime(raw_data.booked_at_dt)

    record_to_be_added = {
        "origin": origin,
        "status": status,
        "user_id": user_id,
        "bus_number": bus_number,
        "route_name": route_name,
        "destination": destination,
        "seat_number": seat_number,
        "booked_at_dt": booked_at_dt,
        "travel_date_dt": travel_date_dt,
    }
    new_bus_bookings = models.BusBookings(**record_to_be_added)
    db.add(new_bus_bookings)
    db.commit()
    db.refresh(new_bus_bookings)
    bus_bookings_inserted_record = new_bus_bookings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bus_bookings_inserted_record": bus_bookings_inserted_record},
    }
    return res


async def put_bus_bookings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBusBookingsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    route_name: str = raw_data.route_name
    origin: str = raw_data.origin
    destination: str = raw_data.destination
    travel_date_dt: str = convert_to_datetime(raw_data.travel_date_dt)
    seat_number: str = raw_data.seat_number
    bus_number: str = raw_data.bus_number
    status: str = raw_data.status
    booked_at_dt: str = convert_to_datetime(raw_data.booked_at_dt)

    query = db.query(models.BusBookings)
    query = query.filter(and_(models.BusBookings.id == id))
    bus_bookings_edited_record = query.first()

    if bus_bookings_edited_record:
        for key, value in {
            "id": id,
            "origin": origin,
            "status": status,
            "user_id": user_id,
            "bus_number": bus_number,
            "route_name": route_name,
            "destination": destination,
            "seat_number": seat_number,
            "booked_at_dt": booked_at_dt,
            "travel_date_dt": travel_date_dt,
        }.items():
            setattr(bus_bookings_edited_record, key, value)

        db.commit()

        db.refresh(bus_bookings_edited_record)

        bus_bookings_edited_record = (
            bus_bookings_edited_record.to_dict()
            if hasattr(bus_bookings_edited_record, "to_dict")
            else vars(bus_bookings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bus_bookings_edited_record": bus_bookings_edited_record},
    }
    return res


async def delete_bus_bookings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BusBookings)
    query = query.filter(and_(models.BusBookings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        bus_bookings_deleted = record_to_delete.to_dict()
    else:
        bus_bookings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bus_bookings_deleted": bus_bookings_deleted},
    }
    return res


async def get_holidays(
    request: Request,
    db: Session,
):

    query = db.query(models.Holidays)

    holidays_all = query.all()
    holidays_all = (
        [new_data.to_dict() for new_data in holidays_all]
        if holidays_all
        else holidays_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"holidays_all": holidays_all},
    }
    return res


async def get_holidays_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Holidays)
    query = query.filter(and_(models.Holidays.id == id))

    holidays_one = query.first()

    holidays_one = (
        (
            holidays_one.to_dict()
            if hasattr(holidays_one, "to_dict")
            else vars(holidays_one)
        )
        if holidays_one
        else holidays_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"holidays_one": holidays_one},
    }
    return res


async def post_holidays(
    request: Request,
    db: Session,
    raw_data: schemas.PostHolidays,
):
    holiday_name: str = raw_data.holiday_name
    holiday_date_dt: str = convert_to_datetime(raw_data.holiday_date_dt)
    holiday_type: str = raw_data.holiday_type
    description: str = raw_data.description
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "created_by": created_by,
        "description": description,
        "holiday_name": holiday_name,
        "holiday_type": holiday_type,
        "created_at_dt": created_at_dt,
        "holiday_date_dt": holiday_date_dt,
    }
    new_holidays = models.Holidays(**record_to_be_added)
    db.add(new_holidays)
    db.commit()
    db.refresh(new_holidays)
    holidays_inserted_record = new_holidays.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"holidays_inserted_record": holidays_inserted_record},
    }
    return res


async def put_holidays_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHolidaysId,
):
    id: str = raw_data.id
    holiday_name: str = raw_data.holiday_name
    holiday_date_dt: str = convert_to_datetime(raw_data.holiday_date_dt)
    holiday_type: str = raw_data.holiday_type
    description: str = raw_data.description
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Holidays)
    query = query.filter(and_(models.Holidays.id == id))
    holidays_edited_record = query.first()

    if holidays_edited_record:
        for key, value in {
            "id": id,
            "created_by": created_by,
            "description": description,
            "holiday_name": holiday_name,
            "holiday_type": holiday_type,
            "created_at_dt": created_at_dt,
            "holiday_date_dt": holiday_date_dt,
        }.items():
            setattr(holidays_edited_record, key, value)

        db.commit()

        db.refresh(holidays_edited_record)

        holidays_edited_record = (
            holidays_edited_record.to_dict()
            if hasattr(holidays_edited_record, "to_dict")
            else vars(holidays_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"holidays_edited_record": holidays_edited_record},
    }
    return res


async def delete_holidays_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Holidays)
    query = query.filter(and_(models.Holidays.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        holidays_deleted = record_to_delete.to_dict()
    else:
        holidays_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"holidays_deleted": holidays_deleted},
    }
    return res


async def get_manpower_assignments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ManpowerAssignments)
    query = query.filter(and_(models.ManpowerAssignments.id == id))

    manpower_assignments_one = query.first()

    manpower_assignments_one = (
        (
            manpower_assignments_one.to_dict()
            if hasattr(manpower_assignments_one, "to_dict")
            else vars(manpower_assignments_one)
        )
        if manpower_assignments_one
        else manpower_assignments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"manpower_assignments_one": manpower_assignments_one},
    }
    return res


async def post_manpower_assignments(
    request: Request,
    db: Session,
    raw_data: schemas.PostManpowerAssignments,
):
    manpower_record_id: Union[int, float] = raw_data.manpower_record_id
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "manpower_record_id": manpower_record_id,
    }
    new_manpower_assignments = models.ManpowerAssignments(**record_to_be_added)
    db.add(new_manpower_assignments)
    db.commit()
    db.refresh(new_manpower_assignments)
    manpower_assignments_inserted_record = new_manpower_assignments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "manpower_assignments_inserted_record": manpower_assignments_inserted_record
        },
    }
    return res


async def put_manpower_assignments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutManpowerAssignmentsId,
):
    id: str = raw_data.id
    manpower_record_id: Union[int, float] = raw_data.manpower_record_id
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ManpowerAssignments)
    query = query.filter(and_(models.ManpowerAssignments.id == id))
    manpower_assignments_edited_record = query.first()

    if manpower_assignments_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "manpower_record_id": manpower_record_id,
        }.items():
            setattr(manpower_assignments_edited_record, key, value)

        db.commit()

        db.refresh(manpower_assignments_edited_record)

        manpower_assignments_edited_record = (
            manpower_assignments_edited_record.to_dict()
            if hasattr(manpower_assignments_edited_record, "to_dict")
            else vars(manpower_assignments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "manpower_assignments_edited_record": manpower_assignments_edited_record
        },
    }
    return res


async def delete_manpower_assignments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ManpowerAssignments)
    query = query.filter(and_(models.ManpowerAssignments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        manpower_assignments_deleted = record_to_delete.to_dict()
    else:
        manpower_assignments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"manpower_assignments_deleted": manpower_assignments_deleted},
    }
    return res


async def get_manpower_records(
    request: Request,
    db: Session,
):

    query = db.query(models.ManpowerRecords)

    manpower_records_all = query.all()
    manpower_records_all = (
        [new_data.to_dict() for new_data in manpower_records_all]
        if manpower_records_all
        else manpower_records_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"manpower_records_all": manpower_records_all},
    }
    return res


async def get_manpower_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ManpowerRecords)
    query = query.filter(and_(models.ManpowerRecords.id == id))

    manpower_records_one = query.first()

    manpower_records_one = (
        (
            manpower_records_one.to_dict()
            if hasattr(manpower_records_one, "to_dict")
            else vars(manpower_records_one)
        )
        if manpower_records_one
        else manpower_records_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"manpower_records_one": manpower_records_one},
    }
    return res


async def get_leave_requests(
    request: Request,
    db: Session,
):

    query = db.query(models.LeaveRequests)

    leave_requests_all = query.all()
    leave_requests_all = (
        [new_data.to_dict() for new_data in leave_requests_all]
        if leave_requests_all
        else leave_requests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_all": leave_requests_all},
    }
    return res


async def get_leave_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaveRequests)
    query = query.filter(and_(models.LeaveRequests.id == id))

    leave_requests_one = query.first()

    leave_requests_one = (
        (
            leave_requests_one.to_dict()
            if hasattr(leave_requests_one, "to_dict")
            else vars(leave_requests_one)
        )
        if leave_requests_one
        else leave_requests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_one": leave_requests_one},
    }
    return res


async def post_manpower_records(
    request: Request,
    db: Session,
    raw_data: schemas.PostManpowerRecords,
):
    department: str = raw_data.department
    required_headcount: Union[int, float] = raw_data.required_headcount
    allocated_headcount: Union[int, float] = raw_data.allocated_headcount
    shift_date_dt: str = convert_to_datetime(raw_data.shift_date_dt)
    shift_type: str = raw_data.shift_type
    status: str = raw_data.status
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "created_by": created_by,
        "department": department,
        "shift_type": shift_type,
        "created_at_dt": created_at_dt,
        "shift_date_dt": shift_date_dt,
        "required_headcount": required_headcount,
        "allocated_headcount": allocated_headcount,
    }
    new_manpower_records = models.ManpowerRecords(**record_to_be_added)
    db.add(new_manpower_records)
    db.commit()
    db.refresh(new_manpower_records)
    manpower_records_inserted_record = new_manpower_records.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"manpower_records_inserted_record": manpower_records_inserted_record},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def post_leave_requests(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeaveRequests,
):
    user_id: Union[int, float] = raw_data.user_id
    leave_type: str = raw_data.leave_type
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    total_days: Union[int, float] = raw_data.total_days
    reason: str = raw_data.reason
    status: str = raw_data.status
    reviewed_by: Union[int, float] = raw_data.reviewed_by
    review_comment: str = raw_data.review_comment
    applied_at_dt: str = convert_to_datetime(raw_data.applied_at_dt)

    record_to_be_added = {
        "reason": reason,
        "status": status,
        "user_id": user_id,
        "leave_type": leave_type,
        "total_days": total_days,
        "end_date_dt": end_date_dt,
        "reviewed_by": reviewed_by,
        "applied_at_dt": applied_at_dt,
        "start_date_dt": start_date_dt,
        "review_comment": review_comment,
    }
    new_leave_requests = models.LeaveRequests(**record_to_be_added)
    db.add(new_leave_requests)
    db.commit()
    db.refresh(new_leave_requests)
    leave_requests_inserted_record = new_leave_requests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_inserted_record": leave_requests_inserted_record},
    }
    return res


async def put_manpower_records_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutManpowerRecordsId,
):
    id: str = raw_data.id
    department: str = raw_data.department
    required_headcount: Union[int, float] = raw_data.required_headcount
    allocated_headcount: Union[int, float] = raw_data.allocated_headcount
    shift_date_dt: str = convert_to_datetime(raw_data.shift_date_dt)
    shift_type: str = raw_data.shift_type
    status: str = raw_data.status
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ManpowerRecords)
    query = query.filter(and_(models.ManpowerRecords.id == id))
    manpower_records_edited_record = query.first()

    if manpower_records_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "created_by": created_by,
            "department": department,
            "shift_type": shift_type,
            "created_at_dt": created_at_dt,
            "shift_date_dt": shift_date_dt,
            "required_headcount": required_headcount,
            "allocated_headcount": allocated_headcount,
        }.items():
            setattr(manpower_records_edited_record, key, value)

        db.commit()

        db.refresh(manpower_records_edited_record)

        manpower_records_edited_record = (
            manpower_records_edited_record.to_dict()
            if hasattr(manpower_records_edited_record, "to_dict")
            else vars(manpower_records_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"manpower_records_edited_record": manpower_records_edited_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """c6VBytUXyfiMdPxGaFfr3Bvqv1rfOsOV-E45mD0zPG4=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def delete_manpower_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ManpowerRecords)
    query = query.filter(and_(models.ManpowerRecords.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        manpower_records_deleted = record_to_delete.to_dict()
    else:
        manpower_records_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"manpower_records_deleted": manpower_records_deleted},
    }
    return res


async def put_leave_requests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeaveRequestsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    leave_type: str = raw_data.leave_type
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    total_days: Union[int, float] = raw_data.total_days
    reason: str = raw_data.reason
    status: str = raw_data.status
    reviewed_by: Union[int, float] = raw_data.reviewed_by
    review_comment: str = raw_data.review_comment
    applied_at_dt: str = convert_to_datetime(raw_data.applied_at_dt)

    query = db.query(models.LeaveRequests)
    query = query.filter(and_(models.LeaveRequests.id == id))
    leave_requests_edited_record = query.first()

    if leave_requests_edited_record:
        for key, value in {
            "id": id,
            "reason": reason,
            "status": status,
            "user_id": user_id,
            "leave_type": leave_type,
            "total_days": total_days,
            "end_date_dt": end_date_dt,
            "reviewed_by": reviewed_by,
            "applied_at_dt": applied_at_dt,
            "start_date_dt": start_date_dt,
            "review_comment": review_comment,
        }.items():
            setattr(leave_requests_edited_record, key, value)

        db.commit()

        db.refresh(leave_requests_edited_record)

        leave_requests_edited_record = (
            leave_requests_edited_record.to_dict()
            if hasattr(leave_requests_edited_record, "to_dict")
            else vars(leave_requests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_edited_record": leave_requests_edited_record},
    }
    return res


async def delete_leave_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaveRequests)
    query = query.filter(and_(models.LeaveRequests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        leave_requests_deleted = record_to_delete.to_dict()
    else:
        leave_requests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_deleted": leave_requests_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
