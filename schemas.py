from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Categories(BaseModel):
    name: str
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadCategories(BaseModel):
    name: str
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlaylistVideos(BaseModel):
    playlist_id: int
    video_id: int
    sequence_number: Optional[Union[int, float]]=None
    added_at_dt: Optional[Any]=None


class ReadPlaylistVideos(BaseModel):
    playlist_id: int
    video_id: int
    sequence_number: Optional[Union[int, float]]=None
    added_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Playlists(BaseModel):
    title: str
    description: Optional[str]=None
    is_channel: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPlaylists(BaseModel):
    title: str
    description: Optional[str]=None
    is_channel: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    role: Optional[str]=None
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    role: Optional[str]=None
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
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


class Videos(BaseModel):
    title: str
    description: Optional[str]=None
    thumbnail_url: Optional[str]=None
    video_url: str
    duration_seconds: Optional[Union[int, float]]=None
    category_id: Optional[Union[int, float]]=None
    is_live: Optional[Union[int, float]]=None
    uploaded_by_user_id: Optional[Union[int, float]]=None
    view_count: Optional[Union[int, float]]=None
    published_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadVideos(BaseModel):
    title: str
    description: Optional[str]=None
    thumbnail_url: Optional[str]=None
    video_url: str
    duration_seconds: Optional[Union[int, float]]=None
    category_id: Optional[Union[int, float]]=None
    is_live: Optional[Union[int, float]]=None
    uploaded_by_user_id: Optional[Union[int, float]]=None
    view_count: Optional[Union[int, float]]=None
    published_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    role: Optional[str]=None
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlaylists(BaseModel):
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    is_channel: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlaylistsId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    is_channel: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlaylistVideos(BaseModel):
    playlist_id: Union[int, float] = Field(...)
    video_id: Union[int, float] = Field(...)
    sequence_number: Optional[Union[int, float]]=None
    added_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlaylistVideosId(BaseModel):
    id: str = Field(..., max_length=100)
    playlist_id: Union[int, float] = Field(...)
    video_id: Union[int, float] = Field(...)
    sequence_number: Optional[Union[int, float]]=None
    added_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCategories(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostVideos(BaseModel):
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    thumbnail_url: Optional[str]=None
    video_url: str = Field(..., max_length=100)
    duration_seconds: Optional[Union[int, float]]=None
    category_id: Optional[Union[int, float]]=None
    is_live: Optional[Union[int, float]]=None
    uploaded_by_user_id: Optional[Union[int, float]]=None
    view_count: Optional[Union[int, float]]=None
    published_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutVideosId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    thumbnail_url: Optional[str]=None
    video_url: str = Field(..., max_length=100)
    duration_seconds: Optional[Union[int, float]]=None
    category_id: Optional[Union[int, float]]=None
    is_live: Optional[Union[int, float]]=None
    uploaded_by_user_id: Optional[Union[int, float]]=None
    view_count: Optional[Union[int, float]]=None
    published_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    role: Optional[str]=None
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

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



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetPlaylistVideosIdQueryParams(BaseModel):
    """Query parameter validation for get_playlist_videos_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlaylistsIdQueryParams(BaseModel):
    """Query parameter validation for get_playlists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlaylistVideosIdQueryParams(BaseModel):
    """Query parameter validation for delete_playlist_videos_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetVideosIdQueryParams(BaseModel):
    """Query parameter validation for get_videos_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlaylistsIdQueryParams(BaseModel):
    """Query parameter validation for delete_playlists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteVideosIdQueryParams(BaseModel):
    """Query parameter validation for delete_videos_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_categories_id"""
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
