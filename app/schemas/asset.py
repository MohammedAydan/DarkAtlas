from pydantic import BaseModel, Field, ConfigDict, AliasChoices
from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime
from app.models.asset import AssetType, AssetStatus

class AssetBase(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    type: AssetType
    value: str = Field(..., min_length=1)
    status: AssetStatus = AssetStatus.ACTIVE
    source: str = Field(..., min_length=1)
    tags: List[str] = Field(default_factory=list)
    metadata_json: Dict[str, Any] = Field(
        default_factory=dict,
        validation_alias=AliasChoices('metadata_json', 'metadata'),
        serialization_alias='metadata'
    )

class AssetCreate(AssetBase):
    pass

class AssetUpdate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    type: Optional[AssetType] = None
    value: Optional[str] = Field(None, min_length=1)
    status: Optional[AssetStatus] = None
    source: Optional[str] = Field(None, min_length=1)
    tags: Optional[List[str]] = None
    metadata_json: Optional[Dict[str, Any]] = Field(
        None,
        validation_alias=AliasChoices('metadata_json', 'metadata'),
        serialization_alias='metadata'
    )

class AssetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: uuid.UUID
    type: AssetType
    value: str
    status: AssetStatus
    first_seen: datetime
    last_seen: datetime
    source: str
    tags: List[str]
    metadata_json: Dict[str, Any] = Field(
        ...,
        validation_alias=AliasChoices('metadata_json', 'metadata'),
        serialization_alias='metadata'
    )

class AssetImportResponse(BaseModel):
    success_count: int
    failed_count: int
    errors: List[Dict[str, Any]] = Field(default_factory=list)

class AssetRelationshipCreate(BaseModel):
    source_asset_id: uuid.UUID
    target_asset_id: uuid.UUID
    relationship_type: str = Field(..., min_length=1)

class AssetRelationshipOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source_asset_id: uuid.UUID
    target_asset_id: uuid.UUID
    relationship_type: str

class AssetGraphOut(BaseModel):
    asset: AssetOut
    relationships: List[AssetRelationshipOut]
    connected_assets: List[AssetOut]
