from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, delete
from typing import List, Optional, Tuple, Any
from app.models.asset import Asset, AssetType, AssetStatus, get_utc_now
from app.schemas.asset import AssetCreate, AssetUpdate
import uuid
from datetime import datetime

# Read operations
async def get_asset(db: AsyncSession, asset_id: uuid.UUID) -> Optional[Asset]:
    result = await db.execute(select(Asset).filter(Asset.id == asset_id))
    return result.scalars().first()

async def get_asset_by_type_value(db: AsyncSession, type_: AssetType, value: str) -> Optional[Asset]:
    result = await db.execute(
        select(Asset).filter(and_(Asset.type == type_, Asset.value == value))
    )
    return result.scalars().first()

async def get_assets(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100,
    type_: Optional[AssetType] = None,
    status: Optional[AssetStatus] = None,
    search: Optional[str] = None
) -> List[Asset]:
    query = select(Asset)
    conditions = []
    if type_:
        conditions.append(Asset.type == type_)
    if status:
        conditions.append(Asset.status == status)
    if search:
        conditions.append(Asset.value.contains(search))
    
    if conditions:
        query = query.where(and_(*conditions))
        
    query = query.order_by(Asset.first_seen.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    return list(result.scalars().all())

# Write operations
async def create_asset(db: AsyncSession, asset_in: AssetCreate) -> Asset:
    db_asset = Asset(
        type=asset_in.type,
        value=asset_in.value,
        status=asset_in.status,
        source=asset_in.source,
        tags=asset_in.tags,
        metadata_json=asset_in.metadata_json
    )
    db.add(db_asset)
    await db.commit()
    await db.refresh(db_asset)
    return db_asset

async def update_asset(db: AsyncSession, db_asset: Asset, asset_in: AssetUpdate) -> Asset:
    # Use model_dump and populate_by_name config allows metadata to be read from metadata_json alias
    update_data = asset_in.model_dump(exclude_unset=True)
    
    # Check if metadata_json was provided via the alias or directly
    if "metadata_json" in update_data:
        db_asset.metadata_json = update_data["metadata_json"]
        
    for field, value in update_data.items():
        if field != "metadata_json":
            setattr(db_asset, field, value)
            
    db_asset.last_seen = get_utc_now()
    
    db.add(db_asset)
    await db.commit()
    await db.refresh(db_asset)
    return db_asset

async def delete_asset(db: AsyncSession, asset_id: uuid.UUID) -> bool:
    result = await db.execute(delete(Asset).where(Asset.id == asset_id))
    await db.commit()
    return (result.rowcount or 0) > 0

async def import_assets_bulk(
    db: AsyncSession,
    assets_data: List[dict]
) -> Tuple[int, int, List[dict]]:
    from pydantic import ValidationError
    from app.schemas.asset import AssetCreate
    from typing import Tuple

    success_count = 0
    failed_count = 0
    errors = []

    for index, item in enumerate(assets_data):
        try:
            # 1. Pydantic validation
            try:
                # Use metadata_json default or let populate_by_name handle alias
                asset_in = AssetCreate(**item)
            except ValidationError as ve:
                failed_count += 1
                errors.append({
                    "index": index,
                    "record": item,
                    "error": "Validation failed: " + str(ve.errors())
                })
                continue

            # 2. Check for duplicate (by value and type)
            existing_asset = await get_asset_by_type_value(db, asset_in.type, asset_in.value)

            if existing_asset:
                # Merge logic
                existing_asset.last_seen = get_utc_now()
                existing_asset.tags = list(set(existing_asset.tags + asset_in.tags))
                
                merged_metadata = dict(existing_asset.metadata_json)
                merged_metadata.update(asset_in.metadata_json)
                existing_asset.metadata_json = merged_metadata

                if existing_asset.status == AssetStatus.STALE:
                    existing_asset.status = AssetStatus.ACTIVE

                db.add(existing_asset)
            else:
                # New asset
                db_asset = Asset(
                    type=asset_in.type,
                    value=asset_in.value,
                    status=asset_in.status,
                    source=asset_in.source,
                    tags=asset_in.tags,
                    metadata_json=asset_in.metadata_json
                )
                db.add(db_asset)

            # 3. Database operation attempt
            try:
                await db.commit()
                success_count += 1
            except Exception as dbe:
                await db.rollback()
                failed_count += 1
                errors.append({
                    "index": index,
                    "record": item,
                    "error": f"Database error: {str(dbe)}"
                })

        except Exception as e:
            failed_count += 1
            errors.append({
                "index": index,
                "record": item,
                "error": f"Unexpected error: {str(e)}"
            })

    return success_count, failed_count, errors

async def create_relationship(
    db: AsyncSession,
    rel_in: Any
) -> Optional[AssetRelationship]:
    from app.models.asset import AssetRelationship
    # Check if both assets exist first
    source = await get_asset(db, rel_in.source_asset_id)
    target = await get_asset(db, rel_in.target_asset_id)
    if not source or not target:
        return None

    # Check if duplicate relationship already exists
    stmt = select(AssetRelationship).filter(
        and_(
            AssetRelationship.source_asset_id == rel_in.source_asset_id,
            AssetRelationship.target_asset_id == rel_in.target_asset_id
        )
    )
    result = await db.execute(stmt)
    existing_rel = result.scalars().first()
    if existing_rel:
        existing_rel.relationship_type = rel_in.relationship_type
        db.add(existing_rel)
        await db.commit()
        await db.refresh(existing_rel)
        return existing_rel

    db_rel = AssetRelationship(
        source_asset_id=rel_in.source_asset_id,
        target_asset_id=rel_in.target_asset_id,
        relationship_type=rel_in.relationship_type
    )
    db.add(db_rel)
    await db.commit()
    await db.refresh(db_rel)
    return db_rel

async def get_asset_graph(
    db: AsyncSession,
    asset_id: uuid.UUID
) -> Optional[Tuple[Asset, List[AssetRelationship], List[Asset]]]:
    from app.models.asset import AssetRelationship
    target_asset = await get_asset(db, asset_id)
    if not target_asset:
        return None

    stmt = select(AssetRelationship).filter(
        or_(
            AssetRelationship.source_asset_id == asset_id,
            AssetRelationship.target_asset_id == asset_id
        )
    )
    result = await db.execute(stmt)
    relationships = list(result.scalars().all())

    connected_ids = set()
    for rel in relationships:
        if rel.source_asset_id != asset_id:
            connected_ids.add(rel.source_asset_id)
        if rel.target_asset_id != asset_id:
            connected_ids.add(rel.target_asset_id)

    connected_assets = []
    if connected_ids:
        stmt_assets = select(Asset).filter(Asset.id.in_(list(connected_ids)))
        res_assets = await db.execute(stmt_assets)
        connected_assets = list(res_assets.scalars().all())

    return target_asset, relationships, connected_assets


