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




class AppIntegrations(Base):
    __tablename__ = "app_integrations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    app_package_name = Column(String)
    display_name = Column(String)
    supported_commands = Column(String, nullable=True)
    permission_granted = Column(Integer)
    last_used_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AssistantPreferences(Base):
    __tablename__ = "assistant_preferences"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    response_speed = Column(String)
    confirmation_audio_volume = Column(Integer)
    simplified_vocabulary = Column(Integer)
    listening_timeout_seconds = Column(Integer)
    high_contrast_mode = Column(Integer)
    large_transcription_text = Column(Integer)
    assistant_personality = Column(String)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CommandLogs(Base):
    __tablename__ = "command_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    raw_transcript = Column(String)
    parsed_intent = Column(String, nullable=True)
    target_module = Column(String, nullable=True)
    action_taken = Column(String, nullable=True)
    success_status = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class DeviceControlStates(Base):
    __tablename__ = "device_control_states"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    control_key = Column(String)
    control_label = Column(String)
    current_value = Column(String, nullable=True)
    last_command_transcript = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    display_name = Column(String)
    wake_word = Column(String)
    preferred_language = Column(String)
    privacy_mode = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class RoutineExecutionLogs(Base):
    __tablename__ = "routine_execution_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    routine_id = Column(Integer)
    user_id = Column(Integer)
    execution_status = Column(Integer)
    steps_completed = Column(Integer)
    total_steps = Column(Integer)
    error_detail = Column(String, nullable=True)
    executed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Routines(Base):
    __tablename__ = "routines"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    routine_name = Column(String)
    trigger_phrase = Column(String)
    action_sequence = Column(String)
    is_active = Column(Integer)
    last_triggered_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserPermissions(Base):
    __tablename__ = "user_permissions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    permission_key = Column(String)
    permission_label = Column(String)
    is_granted = Column(Integer)
    granted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    revoked_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class VoiceSessions(Base):
    __tablename__ = "voice_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    session_start_dt = Column(DateTime, server_default=text_sql("now()"))
    session_end_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    total_commands = Column(Integer)
    processing_mode = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


