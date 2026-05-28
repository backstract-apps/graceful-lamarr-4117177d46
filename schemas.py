from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AppIntegrations(BaseModel):
    user_id: int
    app_package_name: str
    display_name: str
    supported_commands: Optional[str]=None
    permission_granted: int
    last_used_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadAppIntegrations(BaseModel):
    user_id: int
    app_package_name: str
    display_name: str
    supported_commands: Optional[str]=None
    permission_granted: int
    last_used_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AssistantPreferences(BaseModel):
    user_id: int
    response_speed: str
    confirmation_audio_volume: int
    simplified_vocabulary: int
    listening_timeout_seconds: int
    high_contrast_mode: int
    large_transcription_text: int
    assistant_personality: str
    updated_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadAssistantPreferences(BaseModel):
    user_id: int
    response_speed: str
    confirmation_audio_volume: int
    simplified_vocabulary: int
    listening_timeout_seconds: int
    high_contrast_mode: int
    large_transcription_text: int
    assistant_personality: str
    updated_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CommandLogs(BaseModel):
    user_id: int
    raw_transcript: str
    parsed_intent: Optional[str]=None
    target_module: Optional[str]=None
    action_taken: Optional[str]=None
    success_status: int
    created_at_dt: Optional[Any]=None


class ReadCommandLogs(BaseModel):
    user_id: int
    raw_transcript: str
    parsed_intent: Optional[str]=None
    target_module: Optional[str]=None
    action_taken: Optional[str]=None
    success_status: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DeviceControlStates(BaseModel):
    user_id: int
    control_key: str
    control_label: str
    current_value: Optional[str]=None
    last_command_transcript: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadDeviceControlStates(BaseModel):
    user_id: int
    control_key: str
    control_label: str
    current_value: Optional[str]=None
    last_command_transcript: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    display_name: str
    wake_word: str
    preferred_language: str
    privacy_mode: str
    created_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    display_name: str
    wake_word: str
    preferred_language: str
    privacy_mode: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RoutineExecutionLogs(BaseModel):
    routine_id: int
    user_id: int
    execution_status: int
    steps_completed: int
    total_steps: int
    error_detail: Optional[str]=None
    executed_at_dt: Optional[Any]=None


class ReadRoutineExecutionLogs(BaseModel):
    routine_id: int
    user_id: int
    execution_status: int
    steps_completed: int
    total_steps: int
    error_detail: Optional[str]=None
    executed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Routines(BaseModel):
    user_id: int
    routine_name: str
    trigger_phrase: str
    action_sequence: str
    is_active: int
    last_triggered_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadRoutines(BaseModel):
    user_id: int
    routine_name: str
    trigger_phrase: str
    action_sequence: str
    is_active: int
    last_triggered_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserPermissions(BaseModel):
    user_id: int
    permission_key: str
    permission_label: str
    is_granted: int
    granted_at_dt: Optional[Any]=None
    revoked_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadUserPermissions(BaseModel):
    user_id: int
    permission_key: str
    permission_label: str
    is_granted: int
    granted_at_dt: Optional[Any]=None
    revoked_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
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


class VoiceSessions(BaseModel):
    user_id: int
    session_start_dt: Any
    session_end_dt: Optional[Any]=None
    total_commands: int
    processing_mode: str
    created_at_dt: Optional[Any]=None


class ReadVoiceSessions(BaseModel):
    user_id: int
    session_start_dt: Any
    session_end_dt: Optional[Any]=None
    total_commands: int
    processing_mode: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostVoiceSessions(BaseModel):
    user_id: int = Field(...)
    session_start_dt: str = Field(..., max_length=100)
    session_end_dt: Optional[str]=None
    total_commands: int = Field(...)
    processing_mode: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutVoiceSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    session_start_dt: str = Field(..., max_length=100)
    session_end_dt: Optional[str]=None
    total_commands: int = Field(...)
    processing_mode: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAssistantPreferences(BaseModel):
    user_id: int = Field(...)
    response_speed: str = Field(..., max_length=20)
    confirmation_audio_volume: int = Field(...)
    simplified_vocabulary: int = Field(...)
    listening_timeout_seconds: int = Field(...)
    high_contrast_mode: int = Field(...)
    large_transcription_text: int = Field(...)
    assistant_personality: str = Field(..., max_length=50)
    updated_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAssistantPreferencesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    response_speed: str = Field(..., max_length=20)
    confirmation_audio_volume: int = Field(...)
    simplified_vocabulary: int = Field(...)
    listening_timeout_seconds: int = Field(...)
    high_contrast_mode: int = Field(...)
    large_transcription_text: int = Field(...)
    assistant_personality: str = Field(..., max_length=50)
    updated_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRoutines(BaseModel):
    user_id: int = Field(...)
    routine_name: str = Field(..., max_length=100)
    trigger_phrase: str = Field(..., max_length=100)
    action_sequence: str = Field(..., max_length=100)
    is_active: int = Field(...)
    last_triggered_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRoutinesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    routine_name: str = Field(..., max_length=100)
    trigger_phrase: str = Field(..., max_length=100)
    action_sequence: str = Field(..., max_length=100)
    is_active: Union[int, float] = Field(...)
    last_triggered_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    display_name: str = Field(..., max_length=100)
    wake_word: str = Field(..., max_length=50)
    preferred_language: str = Field(..., max_length=10)
    privacy_mode: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    display_name: str = Field(..., max_length=100)
    wake_word: str = Field(..., max_length=50)
    preferred_language: str = Field(..., max_length=10)
    privacy_mode: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserPermissions(BaseModel):
    user_id: Union[int, float] = Field(...)
    permission_key: str = Field(..., max_length=100)
    permission_label: str = Field(..., max_length=150)
    is_granted: Union[int, float] = Field(...)
    granted_at_dt: Optional[str]=None
    revoked_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserPermissionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    permission_key: str = Field(..., max_length=100)
    permission_label: str = Field(..., max_length=150)
    is_granted: Union[int, float] = Field(...)
    granted_at_dt: Optional[str]=None
    revoked_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAppIntegrations(BaseModel):
    user_id: Union[int, float] = Field(...)
    app_package_name: str = Field(..., max_length=150)
    display_name: str = Field(..., max_length=100)
    supported_commands: Optional[str]=None
    permission_granted: Union[int, float] = Field(...)
    last_used_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAppIntegrationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    app_package_name: str = Field(..., max_length=150)
    display_name: str = Field(..., max_length=100)
    supported_commands: Optional[str]=None
    permission_granted: Union[int, float] = Field(...)
    last_used_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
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



class PostDeviceControlStates(BaseModel):
    user_id: Union[int, float] = Field(...)
    control_key: str = Field(..., max_length=50)
    control_label: str = Field(..., max_length=100)
    current_value: Optional[str]=None
    last_command_transcript: Optional[str]=None
    updated_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDeviceControlStatesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    control_key: str = Field(..., max_length=50)
    control_label: str = Field(..., max_length=100)
    current_value: Optional[str]=None
    last_command_transcript: Optional[str]=None
    updated_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRoutineExecutionLogs(BaseModel):
    routine_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    execution_status: Union[int, float] = Field(...)
    steps_completed: Union[int, float] = Field(...)
    total_steps: Union[int, float] = Field(...)
    error_detail: Optional[str]=None
    executed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRoutineExecutionLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    routine_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    execution_status: Union[int, float] = Field(...)
    steps_completed: Union[int, float] = Field(...)
    total_steps: Union[int, float] = Field(...)
    error_detail: Optional[str]=None
    executed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCommandLogs(BaseModel):
    user_id: Union[int, float] = Field(...)
    raw_transcript: str = Field(..., max_length=100)
    parsed_intent: Optional[str]=None
    target_module: Optional[str]=None
    action_taken: Optional[str]=None
    success_status: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCommandLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    raw_transcript: str = Field(..., max_length=100)
    parsed_intent: Optional[str]=None
    target_module: Optional[str]=None
    action_taken: Optional[str]=None
    success_status: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetVoiceSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_voice_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteVoiceSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_voice_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAssistantPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for get_assistant_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRoutinesIdQueryParams(BaseModel):
    """Query parameter validation for get_routines_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRoutinesIdQueryParams(BaseModel):
    """Query parameter validation for delete_routines_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserPermissionsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_permissions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserPermissionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_permissions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAppIntegrationsIdQueryParams(BaseModel):
    """Query parameter validation for get_app_integrations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAssistantPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_assistant_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAppIntegrationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_app_integrations_id"""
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


class GetDeviceControlStatesIdQueryParams(BaseModel):
    """Query parameter validation for get_device_control_states_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRoutineExecutionLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_routine_execution_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCommandLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_command_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCommandLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_command_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDeviceControlStatesIdQueryParams(BaseModel):
    """Query parameter validation for delete_device_control_states_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRoutineExecutionLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_routine_execution_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
