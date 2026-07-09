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


async def get_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.Categories)

    categories_all = query.all()
    categories_all = (
        [new_data.to_dict() for new_data in categories_all]
        if categories_all
        else categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_all": categories_all},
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


async def get_playlist_videos(
    request: Request,
    db: Session,
):

    query = db.query(models.PlaylistVideos)

    playlist_videos_all = query.all()
    playlist_videos_all = (
        [new_data.to_dict() for new_data in playlist_videos_all]
        if playlist_videos_all
        else playlist_videos_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlist_videos_all": playlist_videos_all},
    }
    return res


async def get_playlist_videos_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlaylistVideos)
    query = query.filter(and_(models.PlaylistVideos.id == id))

    playlist_videos_one = query.first()

    playlist_videos_one = (
        (
            playlist_videos_one.to_dict()
            if hasattr(playlist_videos_one, "to_dict")
            else vars(playlist_videos_one)
        )
        if playlist_videos_one
        else playlist_videos_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlist_videos_one": playlist_videos_one},
    }
    return res


async def get_playlists(
    request: Request,
    db: Session,
):

    query = db.query(models.Playlists)

    playlists_all = query.all()
    playlists_all = (
        [new_data.to_dict() for new_data in playlists_all]
        if playlists_all
        else playlists_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlists_all": playlists_all},
    }
    return res


async def get_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    categories_one = query.first()

    categories_one = (
        (
            categories_one.to_dict()
            if hasattr(categories_one, "to_dict")
            else vars(categories_one)
        )
        if categories_one
        else categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_one": categories_one},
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
    role: str = raw_data.role
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "role": role,
        "user_id": user_id,
        "avatar_url": avatar_url,
        "display_name": display_name,
        "created_at_dt": created_at_dt,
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


async def get_playlists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Playlists)
    query = query.filter(and_(models.Playlists.id == id))

    playlists_one = query.first()

    playlists_one = (
        (
            playlists_one.to_dict()
            if hasattr(playlists_one, "to_dict")
            else vars(playlists_one)
        )
        if playlists_one
        else playlists_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlists_one": playlists_one},
    }
    return res


async def post_playlists(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlaylists,
):
    title: str = raw_data.title
    description: str = raw_data.description
    is_channel: Union[int, float] = raw_data.is_channel
    created_by_user_id: Union[int, float] = raw_data.created_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "is_channel": is_channel,
        "description": description,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "created_by_user_id": created_by_user_id,
    }
    new_playlists = models.Playlists(**record_to_be_added)
    db.add(new_playlists)
    db.commit()
    db.refresh(new_playlists)
    playlists_inserted_record = new_playlists.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlists_inserted_record": playlists_inserted_record},
    }
    return res


async def put_playlists_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlaylistsId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    description: str = raw_data.description
    is_channel: Union[int, float] = raw_data.is_channel
    created_by_user_id: Union[int, float] = raw_data.created_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Playlists)
    query = query.filter(and_(models.Playlists.id == id))
    playlists_edited_record = query.first()

    if playlists_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "is_channel": is_channel,
            "description": description,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "created_by_user_id": created_by_user_id,
        }.items():
            setattr(playlists_edited_record, key, value)

        db.commit()

        db.refresh(playlists_edited_record)

        playlists_edited_record = (
            playlists_edited_record.to_dict()
            if hasattr(playlists_edited_record, "to_dict")
            else vars(playlists_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlists_edited_record": playlists_edited_record},
    }
    return res


async def post_playlist_videos(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlaylistVideos,
):
    playlist_id: Union[int, float] = raw_data.playlist_id
    video_id: Union[int, float] = raw_data.video_id
    sequence_number: Union[int, float] = raw_data.sequence_number
    added_at_dt: str = convert_to_datetime(raw_data.added_at_dt)

    record_to_be_added = {
        "video_id": video_id,
        "added_at_dt": added_at_dt,
        "playlist_id": playlist_id,
        "sequence_number": sequence_number,
    }
    new_playlist_videos = models.PlaylistVideos(**record_to_be_added)
    db.add(new_playlist_videos)
    db.commit()
    db.refresh(new_playlist_videos)
    playlist_videos_inserted_record = new_playlist_videos.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlist_videos_inserted_record": playlist_videos_inserted_record},
    }
    return res


async def put_playlist_videos_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlaylistVideosId,
):
    id: str = raw_data.id
    playlist_id: Union[int, float] = raw_data.playlist_id
    video_id: Union[int, float] = raw_data.video_id
    sequence_number: Union[int, float] = raw_data.sequence_number
    added_at_dt: str = convert_to_datetime(raw_data.added_at_dt)

    query = db.query(models.PlaylistVideos)
    query = query.filter(and_(models.PlaylistVideos.id == id))
    playlist_videos_edited_record = query.first()

    if playlist_videos_edited_record:
        for key, value in {
            "id": id,
            "video_id": video_id,
            "added_at_dt": added_at_dt,
            "playlist_id": playlist_id,
            "sequence_number": sequence_number,
        }.items():
            setattr(playlist_videos_edited_record, key, value)

        db.commit()

        db.refresh(playlist_videos_edited_record)

        playlist_videos_edited_record = (
            playlist_videos_edited_record.to_dict()
            if hasattr(playlist_videos_edited_record, "to_dict")
            else vars(playlist_videos_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlist_videos_edited_record": playlist_videos_edited_record},
    }
    return res


async def post_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostCategories,
):
    name: str = raw_data.name
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "description": description,
        "created_at_dt": created_at_dt,
    }
    new_categories = models.Categories(**record_to_be_added)
    db.add(new_categories)
    db.commit()
    db.refresh(new_categories)
    categories_inserted_record = new_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_inserted_record": categories_inserted_record},
    }
    return res


async def get_videos(
    request: Request,
    db: Session,
):

    query = db.query(models.Videos)

    videos_all = query.all()
    videos_all = (
        [new_data.to_dict() for new_data in videos_all] if videos_all else videos_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"videos_all": videos_all},
    }
    return res


async def delete_playlist_videos_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlaylistVideos)
    query = query.filter(and_(models.PlaylistVideos.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        playlist_videos_deleted = record_to_delete.to_dict()
    else:
        playlist_videos_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlist_videos_deleted": playlist_videos_deleted},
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

    secret_key = """Nt-bE_m3_hJYzYSOz7OIvBJaotv1Ps9DU-CFtBQ3IGk="""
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


async def get_videos_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Videos)
    query = query.filter(and_(models.Videos.id == id))

    videos_one = query.first()

    videos_one = (
        (videos_one.to_dict() if hasattr(videos_one, "to_dict") else vars(videos_one))
        if videos_one
        else videos_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"videos_one": videos_one},
    }
    return res


async def delete_playlists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Playlists)
    query = query.filter(and_(models.Playlists.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        playlists_deleted = record_to_delete.to_dict()
    else:
        playlists_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlists_deleted": playlists_deleted},
    }
    return res


async def put_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCategoriesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))
    categories_edited_record = query.first()

    if categories_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "description": description,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(categories_edited_record, key, value)

        db.commit()

        db.refresh(categories_edited_record)

        categories_edited_record = (
            categories_edited_record.to_dict()
            if hasattr(categories_edited_record, "to_dict")
            else vars(categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_edited_record": categories_edited_record},
    }
    return res


async def post_videos(
    request: Request,
    db: Session,
    raw_data: schemas.PostVideos,
):
    title: str = raw_data.title
    description: str = raw_data.description
    thumbnail_url: str = raw_data.thumbnail_url
    video_url: str = raw_data.video_url
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    category_id: Union[int, float] = raw_data.category_id
    is_live: Union[int, float] = raw_data.is_live
    uploaded_by_user_id: Union[int, float] = raw_data.uploaded_by_user_id
    view_count: Union[int, float] = raw_data.view_count
    published_at_dt: str = convert_to_datetime(raw_data.published_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "is_live": is_live,
        "video_url": video_url,
        "view_count": view_count,
        "category_id": category_id,
        "description": description,
        "created_at_dt": created_at_dt,
        "thumbnail_url": thumbnail_url,
        "updated_at_dt": updated_at_dt,
        "published_at_dt": published_at_dt,
        "duration_seconds": duration_seconds,
        "uploaded_by_user_id": uploaded_by_user_id,
    }
    new_videos = models.Videos(**record_to_be_added)
    db.add(new_videos)
    db.commit()
    db.refresh(new_videos)
    videos_inserted_record = new_videos.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"videos_inserted_record": videos_inserted_record},
    }
    return res


async def put_videos_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVideosId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    description: str = raw_data.description
    thumbnail_url: str = raw_data.thumbnail_url
    video_url: str = raw_data.video_url
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    category_id: Union[int, float] = raw_data.category_id
    is_live: Union[int, float] = raw_data.is_live
    uploaded_by_user_id: Union[int, float] = raw_data.uploaded_by_user_id
    view_count: Union[int, float] = raw_data.view_count
    published_at_dt: str = convert_to_datetime(raw_data.published_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Videos)
    query = query.filter(and_(models.Videos.id == id))
    videos_edited_record = query.first()

    if videos_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "is_live": is_live,
            "video_url": video_url,
            "view_count": view_count,
            "category_id": category_id,
            "description": description,
            "created_at_dt": created_at_dt,
            "thumbnail_url": thumbnail_url,
            "updated_at_dt": updated_at_dt,
            "published_at_dt": published_at_dt,
            "duration_seconds": duration_seconds,
            "uploaded_by_user_id": uploaded_by_user_id,
        }.items():
            setattr(videos_edited_record, key, value)

        db.commit()

        db.refresh(videos_edited_record)

        videos_edited_record = (
            videos_edited_record.to_dict()
            if hasattr(videos_edited_record, "to_dict")
            else vars(videos_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"videos_edited_record": videos_edited_record},
    }
    return res


async def delete_videos_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Videos)
    query = query.filter(and_(models.Videos.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        videos_deleted = record_to_delete.to_dict()
    else:
        videos_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"videos_deleted": videos_deleted},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "user_id": user_id,
            "avatar_url": avatar_url,
            "display_name": display_name,
            "created_at_dt": created_at_dt,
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


async def delete_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        categories_deleted = record_to_delete.to_dict()
    else:
        categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_deleted": categories_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzcmF5NTg0MjBAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiNGU1ZTAwZGE3NTM5NDY4NDkxYzczZTE5YzA4NDZlZWMiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjExNCIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiU2Fuam95UmF5IiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzg0MjAyMTgyLCAiZXhwaXJ5X3RpbWUiOiAxNzg0MjAyMTgyfVxcwSKFMjLtI6lBZRY4r9A26KpC_d_Ek-UouHU7Y7eYIgwqEUN_1tFyaKi1rN1wrOT-i-izVobJrUpVGBh1hQk",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_0a4c5821c3664e6caa24c02a62e677cb",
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

    secret_key = """Nt-bE_m3_hJYzYSOz7OIvBJaotv1Ps9DU-CFtBQ3IGk="""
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
            """Nt-bE_m3_hJYzYSOz7OIvBJaotv1Ps9DU-CFtBQ3IGk=""",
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
