from fastapi import APIRouter, Query
from typing import Optional
from backend.services.data_service import DataService

router = APIRouter(tags=["Dataset Explorer"])

@router.get("/dataset/metadata")
def get_dataset_metadata():
    data_svc = DataService.get_instance()
    return data_svc.get_metadata()

@router.get("/dataset/records")
def get_dataset_records(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=10, le=200),
    search: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
    land_cover: Optional[str] = Query(None),
    flood_status: Optional[str] = Query(None),
    sort_by: Optional[str] = Query(None),
    sort_desc: bool = Query(False),
):
    data_svc = DataService.get_instance()
    return data_svc.get_paginated_records(
        page=page,
        page_size=page_size,
        search=search,
        region=region,
        land_cover=land_cover,
        flood_status=flood_status,
        sort_by=sort_by,
        sort_desc=sort_desc,
    )

@router.get("/dataset/eda")
def get_dataset_eda():
    data_svc = DataService.get_instance()
    return data_svc.get_eda_data()
