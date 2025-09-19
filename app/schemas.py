from pydantic import BaseModel
from typing import List, Optional

class ActivityBase(BaseModel):
    name: str
    parent_id: Optional[int] = None
    level: int = 1

class ActivityCreate(ActivityBase):
    pass

class Activity(ActivityBase):
    id: int
    children: List['Activity'] = []

    class Config:
        from_attributes = True

class BuildingBase(BaseModel):
    address: str
    latitude: float
    longitude: float

class BuildingCreate(BuildingBase):
    pass

class Building(BuildingBase):
    id: int

    class Config:
        from_attributes = True

class OrganizationBase(BaseModel):
    name: str
    phone_numbers: str
    building_id: int

class OrganizationCreate(OrganizationBase):
    activity_ids: List[int] = []

class Organization(OrganizationBase):
    id: int
    building: Building
    activities: List[Activity] = []

    class Config:
        from_attributes = True

# Update forward refs
Activity.update_forward_refs()