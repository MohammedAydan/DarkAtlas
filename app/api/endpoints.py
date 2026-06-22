from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import uuid

from app.core.database import get_db
from app.core.security import verify_api_key
from app.models.asset import AssetType, AssetStatus
from app.schemas.asset import (
    AssetCreate,
    AssetUpdate,
    AssetOut,
    AssetImportResponse,
    AssetRelationshipCreate,
    AssetRelationshipOut,
    AssetGraphOut
)
from app.crud import asset as crud

router = APIRouter(prefix="/assets", tags=["Assets"])

# Write endpoints (require API Key)

@router.post("", response_model=AssetOut, status_code=status.HTTP_201_CREATED)
async def create_asset_endpoint(
    asset_in: AssetCreate,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key)
):
    existing = await crud.get_asset_by_type_value(db, asset_in.type, asset_in.value)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Asset with this type and value already exists."
        )
    return await crud.create_asset(db, asset_in)

@router.put("/{asset_id}", response_model=AssetOut)
async def update_asset_endpoint(
    asset_id: uuid.UUID,
    asset_in: AssetUpdate,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key)
):
    db_asset = await crud.get_asset(db, asset_id)
    if not db_asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found."
        )
    return await crud.update_asset(db, db_asset, asset_in)

@router.delete("/{asset_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_asset_endpoint(
    asset_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key)
):
    deleted = await crud.delete_asset(db, asset_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found."
        )

@router.post("/import", response_model=AssetImportResponse)
async def import_assets_endpoint(
    assets_data: List[dict],
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key)
):
    success_count, failed_count, errors = await crud.import_assets_bulk(db, assets_data)
    return AssetImportResponse(
        success_count=success_count,
        failed_count=failed_count,
        errors=errors
    )

@router.post("/relationships", response_model=AssetRelationshipOut, status_code=status.HTTP_201_CREATED)
async def create_relationship_endpoint(
    rel_in: AssetRelationshipCreate,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key)
):
    rel = await crud.create_relationship(db, rel_in)
    if not rel:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not create relationship. Ensure both source and target assets exist."
        )
    return rel

# Read endpoints (public)

@router.get("", response_model=List[AssetOut])
async def list_assets_endpoint(
    type: Optional[AssetType] = None,
    status: Optional[AssetStatus] = None,
    search: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    return await crud.get_assets(
        db,
        skip=skip,
        limit=limit,
        type_=type,
        status=status,
        search=search
    )

@router.get("/{asset_id}", response_model=AssetOut)
async def get_asset_endpoint(
    asset_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    db_asset = await crud.get_asset(db, asset_id)
    if not db_asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found."
        )
    return db_asset

@router.get("/{asset_id}/graph", response_model=AssetGraphOut)
async def get_asset_graph_endpoint(
    asset_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    graph = await crud.get_asset_graph(db, asset_id)
    if not graph:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found."
        )
    target_asset, relationships, connected_assets = graph
    return AssetGraphOut(
        asset=target_asset,
        relationships=relationships,
        connected_assets=connected_assets
    )
