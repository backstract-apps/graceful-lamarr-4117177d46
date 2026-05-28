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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzaGl2YW1rYW5hdGhlLndlYm1vYnJpbEBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICJiOGMzNmE4ZDhhODM0ODY1OTMxZTFmMGQ3ZDlhZWZlOCIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJTaGl2YW1LYW5hdGhlIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgwMzk1NzM1LCAiZXhwaXJ5X3RpbWUiOiAxNzgwMzk1NzM1fXGnqq6J9BD7kwgK5lVp4S2FxJIj_3kJ2t1Hx1k2WM0vtaIbXWuv7ySQy3KNve2OxxdKv1ArupoISOINJ8Lo7gI",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_e9d95e9733ab42ef906da7001cb39bbe",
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

    secret_key = """yZXmqPWbLuoSE2Q1iPctRMsLZDABaA5NQMR7i5V8NHE="""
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
            """yZXmqPWbLuoSE2Q1iPctRMsLZDABaA5NQMR7i5V8NHE=""",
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


async def get_voice_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.VoiceSessions)

    voice_sessions_all = query.all()
    voice_sessions_all = (
        [new_data.to_dict() for new_data in voice_sessions_all]
        if voice_sessions_all
        else voice_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voice_sessions_all": voice_sessions_all},
    }
    return res


async def get_voice_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.VoiceSessions)
    query = query.filter(and_(models.VoiceSessions.id == id))

    voice_sessions_one = query.first()

    voice_sessions_one = (
        (
            voice_sessions_one.to_dict()
            if hasattr(voice_sessions_one, "to_dict")
            else vars(voice_sessions_one)
        )
        if voice_sessions_one
        else voice_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voice_sessions_one": voice_sessions_one},
    }
    return res


async def post_voice_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostVoiceSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    session_start_dt: str = convert_to_datetime(raw_data.session_start_dt)
    session_end_dt: str = convert_to_datetime(raw_data.session_end_dt)
    total_commands: Union[int, float] = raw_data.total_commands
    processing_mode: str = raw_data.processing_mode
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "session_end_dt": session_end_dt,
        "total_commands": total_commands,
        "processing_mode": processing_mode,
        "session_start_dt": session_start_dt,
    }
    new_voice_sessions = models.VoiceSessions(**record_to_be_added)
    db.add(new_voice_sessions)
    db.commit()
    db.refresh(new_voice_sessions)
    voice_sessions_inserted_record = new_voice_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voice_sessions_inserted_record": voice_sessions_inserted_record},
    }
    return res


async def put_voice_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVoiceSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    session_start_dt: str = convert_to_datetime(raw_data.session_start_dt)
    session_end_dt: str = convert_to_datetime(raw_data.session_end_dt)
    total_commands: Union[int, float] = raw_data.total_commands
    processing_mode: str = raw_data.processing_mode
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.VoiceSessions)
    query = query.filter(and_(models.VoiceSessions.id == id))
    voice_sessions_edited_record = query.first()

    if voice_sessions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "session_end_dt": session_end_dt,
            "total_commands": total_commands,
            "processing_mode": processing_mode,
            "session_start_dt": session_start_dt,
        }.items():
            setattr(voice_sessions_edited_record, key, value)

        db.commit()

        db.refresh(voice_sessions_edited_record)

        voice_sessions_edited_record = (
            voice_sessions_edited_record.to_dict()
            if hasattr(voice_sessions_edited_record, "to_dict")
            else vars(voice_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voice_sessions_edited_record": voice_sessions_edited_record},
    }
    return res


async def delete_voice_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.VoiceSessions)
    query = query.filter(and_(models.VoiceSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        voice_sessions_deleted = record_to_delete.to_dict()
    else:
        voice_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voice_sessions_deleted": voice_sessions_deleted},
    }
    return res


async def get_assistant_preferences(
    request: Request,
    db: Session,
):

    query = db.query(models.AssistantPreferences)

    assistant_preferences_all = query.all()
    assistant_preferences_all = (
        [new_data.to_dict() for new_data in assistant_preferences_all]
        if assistant_preferences_all
        else assistant_preferences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assistant_preferences_all": assistant_preferences_all},
    }
    return res


async def get_assistant_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AssistantPreferences)
    query = query.filter(and_(models.AssistantPreferences.id == id))

    assistant_preferences_one = query.first()

    assistant_preferences_one = (
        (
            assistant_preferences_one.to_dict()
            if hasattr(assistant_preferences_one, "to_dict")
            else vars(assistant_preferences_one)
        )
        if assistant_preferences_one
        else assistant_preferences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assistant_preferences_one": assistant_preferences_one},
    }
    return res


async def post_assistant_preferences(
    request: Request,
    db: Session,
    raw_data: schemas.PostAssistantPreferences,
):
    user_id: Union[int, float] = raw_data.user_id
    response_speed: str = raw_data.response_speed
    confirmation_audio_volume: Union[int, float] = raw_data.confirmation_audio_volume
    simplified_vocabulary: Union[int, float] = raw_data.simplified_vocabulary
    listening_timeout_seconds: Union[int, float] = raw_data.listening_timeout_seconds
    high_contrast_mode: Union[int, float] = raw_data.high_contrast_mode
    large_transcription_text: Union[int, float] = raw_data.large_transcription_text
    assistant_personality: str = raw_data.assistant_personality
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "response_speed": response_speed,
        "high_contrast_mode": high_contrast_mode,
        "assistant_personality": assistant_personality,
        "simplified_vocabulary": simplified_vocabulary,
        "large_transcription_text": large_transcription_text,
        "confirmation_audio_volume": confirmation_audio_volume,
        "listening_timeout_seconds": listening_timeout_seconds,
    }
    new_assistant_preferences = models.AssistantPreferences(**record_to_be_added)
    db.add(new_assistant_preferences)
    db.commit()
    db.refresh(new_assistant_preferences)
    assistant_preferences_inserted_record = new_assistant_preferences.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "assistant_preferences_inserted_record": assistant_preferences_inserted_record
        },
    }
    return res


async def put_assistant_preferences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAssistantPreferencesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    response_speed: str = raw_data.response_speed
    confirmation_audio_volume: Union[int, float] = raw_data.confirmation_audio_volume
    simplified_vocabulary: Union[int, float] = raw_data.simplified_vocabulary
    listening_timeout_seconds: Union[int, float] = raw_data.listening_timeout_seconds
    high_contrast_mode: Union[int, float] = raw_data.high_contrast_mode
    large_transcription_text: Union[int, float] = raw_data.large_transcription_text
    assistant_personality: str = raw_data.assistant_personality
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AssistantPreferences)
    query = query.filter(and_(models.AssistantPreferences.id == id))
    assistant_preferences_edited_record = query.first()

    if assistant_preferences_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "response_speed": response_speed,
            "high_contrast_mode": high_contrast_mode,
            "assistant_personality": assistant_personality,
            "simplified_vocabulary": simplified_vocabulary,
            "large_transcription_text": large_transcription_text,
            "confirmation_audio_volume": confirmation_audio_volume,
            "listening_timeout_seconds": listening_timeout_seconds,
        }.items():
            setattr(assistant_preferences_edited_record, key, value)

        db.commit()

        db.refresh(assistant_preferences_edited_record)

        assistant_preferences_edited_record = (
            assistant_preferences_edited_record.to_dict()
            if hasattr(assistant_preferences_edited_record, "to_dict")
            else vars(assistant_preferences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "assistant_preferences_edited_record": assistant_preferences_edited_record
        },
    }
    return res


async def get_routines(
    request: Request,
    db: Session,
):

    query = db.query(models.Routines)

    routines_all = query.all()
    routines_all = (
        [new_data.to_dict() for new_data in routines_all]
        if routines_all
        else routines_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routines_all": routines_all},
    }
    return res


async def get_routines_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Routines)
    query = query.filter(and_(models.Routines.id == id))

    routines_one = query.first()

    routines_one = (
        (
            routines_one.to_dict()
            if hasattr(routines_one, "to_dict")
            else vars(routines_one)
        )
        if routines_one
        else routines_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routines_one": routines_one},
    }
    return res


async def post_routines(
    request: Request,
    db: Session,
    raw_data: schemas.PostRoutines,
):
    user_id: Union[int, float] = raw_data.user_id
    routine_name: str = raw_data.routine_name
    trigger_phrase: str = raw_data.trigger_phrase
    action_sequence: str = raw_data.action_sequence
    is_active: Union[int, float] = raw_data.is_active
    last_triggered_at_dt: str = convert_to_datetime(raw_data.last_triggered_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "is_active": is_active,
        "routine_name": routine_name,
        "created_at_dt": created_at_dt,
        "trigger_phrase": trigger_phrase,
        "action_sequence": action_sequence,
        "last_triggered_at_dt": last_triggered_at_dt,
    }
    new_routines = models.Routines(**record_to_be_added)
    db.add(new_routines)
    db.commit()
    db.refresh(new_routines)
    routines_inserted_record = new_routines.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routines_inserted_record": routines_inserted_record},
    }
    return res


async def put_routines_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRoutinesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    routine_name: str = raw_data.routine_name
    trigger_phrase: str = raw_data.trigger_phrase
    action_sequence: str = raw_data.action_sequence
    is_active: Union[int, float] = raw_data.is_active
    last_triggered_at_dt: str = convert_to_datetime(raw_data.last_triggered_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Routines)
    query = query.filter(and_(models.Routines.id == id))
    routines_edited_record = query.first()

    if routines_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "is_active": is_active,
            "routine_name": routine_name,
            "created_at_dt": created_at_dt,
            "trigger_phrase": trigger_phrase,
            "action_sequence": action_sequence,
            "last_triggered_at_dt": last_triggered_at_dt,
        }.items():
            setattr(routines_edited_record, key, value)

        db.commit()

        db.refresh(routines_edited_record)

        routines_edited_record = (
            routines_edited_record.to_dict()
            if hasattr(routines_edited_record, "to_dict")
            else vars(routines_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routines_edited_record": routines_edited_record},
    }
    return res


async def delete_routines_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Routines)
    query = query.filter(and_(models.Routines.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        routines_deleted = record_to_delete.to_dict()
    else:
        routines_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routines_deleted": routines_deleted},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    wake_word: str = raw_data.wake_word
    preferred_language: str = raw_data.preferred_language
    privacy_mode: str = raw_data.privacy_mode
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "wake_word": wake_word,
        "display_name": display_name,
        "privacy_mode": privacy_mode,
        "created_at_dt": created_at_dt,
        "preferred_language": preferred_language,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    wake_word: str = raw_data.wake_word
    preferred_language: str = raw_data.preferred_language
    privacy_mode: str = raw_data.privacy_mode
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "wake_word": wake_word,
            "display_name": display_name,
            "privacy_mode": privacy_mode,
            "created_at_dt": created_at_dt,
            "preferred_language": preferred_language,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_user_permissions(
    request: Request,
    db: Session,
):

    query = db.query(models.UserPermissions)

    user_permissions_all = query.all()
    user_permissions_all = (
        [new_data.to_dict() for new_data in user_permissions_all]
        if user_permissions_all
        else user_permissions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_permissions_all": user_permissions_all},
    }
    return res


async def get_user_permissions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserPermissions)
    query = query.filter(and_(models.UserPermissions.id == id))

    user_permissions_one = query.first()

    user_permissions_one = (
        (
            user_permissions_one.to_dict()
            if hasattr(user_permissions_one, "to_dict")
            else vars(user_permissions_one)
        )
        if user_permissions_one
        else user_permissions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_permissions_one": user_permissions_one},
    }
    return res


async def post_user_permissions(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserPermissions,
):
    user_id: Union[int, float] = raw_data.user_id
    permission_key: str = raw_data.permission_key
    permission_label: str = raw_data.permission_label
    is_granted: Union[int, float] = raw_data.is_granted
    granted_at_dt: str = convert_to_datetime(raw_data.granted_at_dt)
    revoked_at_dt: str = convert_to_datetime(raw_data.revoked_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "is_granted": is_granted,
        "created_at_dt": created_at_dt,
        "granted_at_dt": granted_at_dt,
        "revoked_at_dt": revoked_at_dt,
        "updated_at_dt": updated_at_dt,
        "permission_key": permission_key,
        "permission_label": permission_label,
    }
    new_user_permissions = models.UserPermissions(**record_to_be_added)
    db.add(new_user_permissions)
    db.commit()
    db.refresh(new_user_permissions)
    user_permissions_inserted_record = new_user_permissions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_permissions_inserted_record": user_permissions_inserted_record},
    }
    return res


async def put_user_permissions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserPermissionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    permission_key: str = raw_data.permission_key
    permission_label: str = raw_data.permission_label
    is_granted: Union[int, float] = raw_data.is_granted
    granted_at_dt: str = convert_to_datetime(raw_data.granted_at_dt)
    revoked_at_dt: str = convert_to_datetime(raw_data.revoked_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserPermissions)
    query = query.filter(and_(models.UserPermissions.id == id))
    user_permissions_edited_record = query.first()

    if user_permissions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "is_granted": is_granted,
            "created_at_dt": created_at_dt,
            "granted_at_dt": granted_at_dt,
            "revoked_at_dt": revoked_at_dt,
            "updated_at_dt": updated_at_dt,
            "permission_key": permission_key,
            "permission_label": permission_label,
        }.items():
            setattr(user_permissions_edited_record, key, value)

        db.commit()

        db.refresh(user_permissions_edited_record)

        user_permissions_edited_record = (
            user_permissions_edited_record.to_dict()
            if hasattr(user_permissions_edited_record, "to_dict")
            else vars(user_permissions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_permissions_edited_record": user_permissions_edited_record},
    }
    return res


async def delete_user_permissions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserPermissions)
    query = query.filter(and_(models.UserPermissions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_permissions_deleted = record_to_delete.to_dict()
    else:
        user_permissions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_permissions_deleted": user_permissions_deleted},
    }
    return res


async def get_app_integrations(
    request: Request,
    db: Session,
):

    query = db.query(models.AppIntegrations)

    app_integrations_all = query.all()
    app_integrations_all = (
        [new_data.to_dict() for new_data in app_integrations_all]
        if app_integrations_all
        else app_integrations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_integrations_all": app_integrations_all},
    }
    return res


async def get_app_integrations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AppIntegrations)
    query = query.filter(and_(models.AppIntegrations.id == id))

    app_integrations_one = query.first()

    app_integrations_one = (
        (
            app_integrations_one.to_dict()
            if hasattr(app_integrations_one, "to_dict")
            else vars(app_integrations_one)
        )
        if app_integrations_one
        else app_integrations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_integrations_one": app_integrations_one},
    }
    return res


async def post_app_integrations(
    request: Request,
    db: Session,
    raw_data: schemas.PostAppIntegrations,
):
    user_id: Union[int, float] = raw_data.user_id
    app_package_name: str = raw_data.app_package_name
    display_name: str = raw_data.display_name
    supported_commands: str = raw_data.supported_commands
    permission_granted: Union[int, float] = raw_data.permission_granted
    last_used_at_dt: str = convert_to_datetime(raw_data.last_used_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "display_name": display_name,
        "created_at_dt": created_at_dt,
        "last_used_at_dt": last_used_at_dt,
        "app_package_name": app_package_name,
        "permission_granted": permission_granted,
        "supported_commands": supported_commands,
    }
    new_app_integrations = models.AppIntegrations(**record_to_be_added)
    db.add(new_app_integrations)
    db.commit()
    db.refresh(new_app_integrations)
    app_integrations_inserted_record = new_app_integrations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_integrations_inserted_record": app_integrations_inserted_record},
    }
    return res


async def put_app_integrations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAppIntegrationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    app_package_name: str = raw_data.app_package_name
    display_name: str = raw_data.display_name
    supported_commands: str = raw_data.supported_commands
    permission_granted: Union[int, float] = raw_data.permission_granted
    last_used_at_dt: str = convert_to_datetime(raw_data.last_used_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AppIntegrations)
    query = query.filter(and_(models.AppIntegrations.id == id))
    app_integrations_edited_record = query.first()

    if app_integrations_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "display_name": display_name,
            "created_at_dt": created_at_dt,
            "last_used_at_dt": last_used_at_dt,
            "app_package_name": app_package_name,
            "permission_granted": permission_granted,
            "supported_commands": supported_commands,
        }.items():
            setattr(app_integrations_edited_record, key, value)

        db.commit()

        db.refresh(app_integrations_edited_record)

        app_integrations_edited_record = (
            app_integrations_edited_record.to_dict()
            if hasattr(app_integrations_edited_record, "to_dict")
            else vars(app_integrations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_integrations_edited_record": app_integrations_edited_record},
    }
    return res


async def delete_assistant_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AssistantPreferences)
    query = query.filter(and_(models.AssistantPreferences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        assistant_preferences_deleted = record_to_delete.to_dict()
    else:
        assistant_preferences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assistant_preferences_deleted": assistant_preferences_deleted},
    }
    return res


async def delete_app_integrations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AppIntegrations)
    query = query.filter(and_(models.AppIntegrations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        app_integrations_deleted = record_to_delete.to_dict()
    else:
        app_integrations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_integrations_deleted": app_integrations_deleted},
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


async def get_device_control_states(
    request: Request,
    db: Session,
):

    query = db.query(models.DeviceControlStates)

    device_control_states_all = query.all()
    device_control_states_all = (
        [new_data.to_dict() for new_data in device_control_states_all]
        if device_control_states_all
        else device_control_states_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"device_control_states_all": device_control_states_all},
    }
    return res


async def get_device_control_states_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DeviceControlStates)
    query = query.filter(and_(models.DeviceControlStates.id == id))

    device_control_states_one = query.first()

    device_control_states_one = (
        (
            device_control_states_one.to_dict()
            if hasattr(device_control_states_one, "to_dict")
            else vars(device_control_states_one)
        )
        if device_control_states_one
        else device_control_states_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"device_control_states_one": device_control_states_one},
    }
    return res


async def post_device_control_states(
    request: Request,
    db: Session,
    raw_data: schemas.PostDeviceControlStates,
):
    user_id: Union[int, float] = raw_data.user_id
    control_key: str = raw_data.control_key
    control_label: str = raw_data.control_label
    current_value: str = raw_data.current_value
    last_command_transcript: str = raw_data.last_command_transcript
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "control_key": control_key,
        "control_label": control_label,
        "created_at_dt": created_at_dt,
        "current_value": current_value,
        "updated_at_dt": updated_at_dt,
        "last_command_transcript": last_command_transcript,
    }
    new_device_control_states = models.DeviceControlStates(**record_to_be_added)
    db.add(new_device_control_states)
    db.commit()
    db.refresh(new_device_control_states)
    device_control_states_inserted_record = new_device_control_states.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "device_control_states_inserted_record": device_control_states_inserted_record
        },
    }
    return res


async def put_device_control_states_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDeviceControlStatesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    control_key: str = raw_data.control_key
    control_label: str = raw_data.control_label
    current_value: str = raw_data.current_value
    last_command_transcript: str = raw_data.last_command_transcript
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DeviceControlStates)
    query = query.filter(and_(models.DeviceControlStates.id == id))
    device_control_states_edited_record = query.first()

    if device_control_states_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "control_key": control_key,
            "control_label": control_label,
            "created_at_dt": created_at_dt,
            "current_value": current_value,
            "updated_at_dt": updated_at_dt,
            "last_command_transcript": last_command_transcript,
        }.items():
            setattr(device_control_states_edited_record, key, value)

        db.commit()

        db.refresh(device_control_states_edited_record)

        device_control_states_edited_record = (
            device_control_states_edited_record.to_dict()
            if hasattr(device_control_states_edited_record, "to_dict")
            else vars(device_control_states_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "device_control_states_edited_record": device_control_states_edited_record
        },
    }
    return res


async def get_routine_execution_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.RoutineExecutionLogs)

    routine_execution_logs_all = query.all()
    routine_execution_logs_all = (
        [new_data.to_dict() for new_data in routine_execution_logs_all]
        if routine_execution_logs_all
        else routine_execution_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routine_execution_logs_all": routine_execution_logs_all},
    }
    return res


async def get_routine_execution_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RoutineExecutionLogs)
    query = query.filter(and_(models.RoutineExecutionLogs.id == id))

    routine_execution_logs_one = query.first()

    routine_execution_logs_one = (
        (
            routine_execution_logs_one.to_dict()
            if hasattr(routine_execution_logs_one, "to_dict")
            else vars(routine_execution_logs_one)
        )
        if routine_execution_logs_one
        else routine_execution_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routine_execution_logs_one": routine_execution_logs_one},
    }
    return res


async def post_routine_execution_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostRoutineExecutionLogs,
):
    routine_id: Union[int, float] = raw_data.routine_id
    user_id: Union[int, float] = raw_data.user_id
    execution_status: Union[int, float] = raw_data.execution_status
    steps_completed: Union[int, float] = raw_data.steps_completed
    total_steps: Union[int, float] = raw_data.total_steps
    error_detail: str = raw_data.error_detail
    executed_at_dt: str = convert_to_datetime(raw_data.executed_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "routine_id": routine_id,
        "total_steps": total_steps,
        "error_detail": error_detail,
        "executed_at_dt": executed_at_dt,
        "steps_completed": steps_completed,
        "execution_status": execution_status,
    }
    new_routine_execution_logs = models.RoutineExecutionLogs(**record_to_be_added)
    db.add(new_routine_execution_logs)
    db.commit()
    db.refresh(new_routine_execution_logs)
    routine_execution_logs_inserted_record = new_routine_execution_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "routine_execution_logs_inserted_record": routine_execution_logs_inserted_record
        },
    }
    return res


async def put_routine_execution_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRoutineExecutionLogsId,
):
    id: str = raw_data.id
    routine_id: Union[int, float] = raw_data.routine_id
    user_id: Union[int, float] = raw_data.user_id
    execution_status: Union[int, float] = raw_data.execution_status
    steps_completed: Union[int, float] = raw_data.steps_completed
    total_steps: Union[int, float] = raw_data.total_steps
    error_detail: str = raw_data.error_detail
    executed_at_dt: str = convert_to_datetime(raw_data.executed_at_dt)

    query = db.query(models.RoutineExecutionLogs)
    query = query.filter(and_(models.RoutineExecutionLogs.id == id))
    routine_execution_logs_edited_record = query.first()

    if routine_execution_logs_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "routine_id": routine_id,
            "total_steps": total_steps,
            "error_detail": error_detail,
            "executed_at_dt": executed_at_dt,
            "steps_completed": steps_completed,
            "execution_status": execution_status,
        }.items():
            setattr(routine_execution_logs_edited_record, key, value)

        db.commit()

        db.refresh(routine_execution_logs_edited_record)

        routine_execution_logs_edited_record = (
            routine_execution_logs_edited_record.to_dict()
            if hasattr(routine_execution_logs_edited_record, "to_dict")
            else vars(routine_execution_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "routine_execution_logs_edited_record": routine_execution_logs_edited_record
        },
    }
    return res


async def get_command_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.CommandLogs)

    command_logs_all = query.all()
    command_logs_all = (
        [new_data.to_dict() for new_data in command_logs_all]
        if command_logs_all
        else command_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"command_logs_all": command_logs_all},
    }
    return res


async def get_command_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CommandLogs)
    query = query.filter(and_(models.CommandLogs.id == id))

    command_logs_one = query.first()

    command_logs_one = (
        (
            command_logs_one.to_dict()
            if hasattr(command_logs_one, "to_dict")
            else vars(command_logs_one)
        )
        if command_logs_one
        else command_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"command_logs_one": command_logs_one},
    }
    return res


async def post_command_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostCommandLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    raw_transcript: str = raw_data.raw_transcript
    parsed_intent: str = raw_data.parsed_intent
    target_module: str = raw_data.target_module
    action_taken: str = raw_data.action_taken
    success_status: Union[int, float] = raw_data.success_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "action_taken": action_taken,
        "created_at_dt": created_at_dt,
        "parsed_intent": parsed_intent,
        "target_module": target_module,
        "raw_transcript": raw_transcript,
        "success_status": success_status,
    }
    new_command_logs = models.CommandLogs(**record_to_be_added)
    db.add(new_command_logs)
    db.commit()
    db.refresh(new_command_logs)
    command_logs_inserted_record = new_command_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"command_logs_inserted_record": command_logs_inserted_record},
    }
    return res


async def put_command_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCommandLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    raw_transcript: str = raw_data.raw_transcript
    parsed_intent: str = raw_data.parsed_intent
    target_module: str = raw_data.target_module
    action_taken: str = raw_data.action_taken
    success_status: Union[int, float] = raw_data.success_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CommandLogs)
    query = query.filter(and_(models.CommandLogs.id == id))
    command_logs_edited_record = query.first()

    if command_logs_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "action_taken": action_taken,
            "created_at_dt": created_at_dt,
            "parsed_intent": parsed_intent,
            "target_module": target_module,
            "raw_transcript": raw_transcript,
            "success_status": success_status,
        }.items():
            setattr(command_logs_edited_record, key, value)

        db.commit()

        db.refresh(command_logs_edited_record)

        command_logs_edited_record = (
            command_logs_edited_record.to_dict()
            if hasattr(command_logs_edited_record, "to_dict")
            else vars(command_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"command_logs_edited_record": command_logs_edited_record},
    }
    return res


async def delete_command_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CommandLogs)
    query = query.filter(and_(models.CommandLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        command_logs_deleted = record_to_delete.to_dict()
    else:
        command_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"command_logs_deleted": command_logs_deleted},
    }
    return res


async def delete_device_control_states_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DeviceControlStates)
    query = query.filter(and_(models.DeviceControlStates.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        device_control_states_deleted = record_to_delete.to_dict()
    else:
        device_control_states_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"device_control_states_deleted": device_control_states_deleted},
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

    secret_key = """yZXmqPWbLuoSE2Q1iPctRMsLZDABaA5NQMR7i5V8NHE="""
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


async def delete_routine_execution_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RoutineExecutionLogs)
    query = query.filter(and_(models.RoutineExecutionLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        routine_execution_logs_deleted = record_to_delete.to_dict()
    else:
        routine_execution_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routine_execution_logs_deleted": routine_execution_logs_deleted},
    }
    return res
