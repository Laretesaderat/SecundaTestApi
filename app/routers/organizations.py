from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import schemas, crud, database

router = APIRouter(prefix="/organizations", tags=["organizations"])

@router.get("/{organization_id}", response_model=schemas.Organization)
def read_organization(organization_id: int, db: Session = Depends(database.get_db)):
    organization = crud.get_organization(db, organization_id=organization_id)
    if organization is None:
        raise HTTPException(status_code=404, detail="Organization not found")
    return organization

@router.get("/building/{building_id}", response_model=List[schemas.Organization])
def read_organizations_by_building(building_id: int, db: Session = Depends(database.get_db)):
    return crud.get_organizations_by_building(db, building_id=building_id)

@router.get("/activity/{activity_id}", response_model=List[schemas.Organization])
def read_organizations_by_activity(activity_id: int, db: Session = Depends(database.get_db)):
    return crud.get_organizations_by_activity(db, activity_id=activity_id)

@router.get("/search/name/{name}", response_model=List[schemas.Organization])
def search_organizations_by_name(name: str, db: Session = Depends(database.get_db)):
    return crud.search_organizations_by_name(db, name=name)

@router.get("/radius/{lat}/{lon}/{radius_km}", response_model=List[schemas.Organization])
def get_organizations_in_radius(lat: float, lon: float, radius_km: float, db: Session = Depends(database.get_db)):
    return crud.get_organizations_in_radius(db, lat=lat, lon=lon, radius_km=radius_km)

@router.get("/rectangle/{min_lat}/{max_lat}/{min_lon}/{max_lon}", response_model=List[schemas.Organization])
def get_organizations_in_rectangle(
    min_lat: float, max_lat: float, min_lon: float, max_lon: float,
    db: Session = Depends(database.get_db)
):
    return crud.get_organizations_in_rectangle(
        db, min_lat=min_lat, max_lat=max_lat, min_lon=min_lon, max_lon=max_lon
    )

@router.post("/", response_model=schemas.Organization)
def create_organization(organization: schemas.OrganizationCreate, db: Session = Depends(database.get_db)):
    return crud.create_organization(db=db, organization=organization)