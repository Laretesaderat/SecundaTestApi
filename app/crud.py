from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, func, text
from geopy.distance import geodesic
from . import models, schemas


def get_organization(db: Session, organization_id: int):
    return db.query(models.Organization).filter(models.Organization.id == organization_id).first()


def get_organizations_by_building(db: Session, building_id: int):
    return db.query(models.Organization).filter(models.Organization.building_id == building_id).all()


def get_organizations_by_activity(db: Session, activity_id: int):
    # Get all child activities including the specified one
    activity = db.query(models.Activity).filter(models.Activity.id == activity_id).first()
    if not activity:
        return []

    # Get all descendant activity IDs
    activity_ids = get_all_descendant_ids(db, activity_id)
    activity_ids.append(activity_id)

    organizations = db.query(models.Organization).join(
        models.Organization.activities
    ).filter(models.Activity.id.in_(activity_ids)).all()

    return organizations


def get_organizations_in_radius(db: Session, lat: float, lon: float, radius_km: float):
    buildings = db.query(models.Building).all()
    organizations_in_radius = []

    for building in buildings:
        distance = geodesic((lat, lon), (building.latitude, building.longitude)).km
        if distance <= radius_km:
            organizations_in_radius.extend(building.organizations)

    return organizations_in_radius


def get_organizations_in_rectangle(db: Session, min_lat: float, max_lat: float, min_lon: float, max_lon: float):
    buildings = db.query(models.Building).filter(
        and_(
            models.Building.latitude >= min_lat,
            models.Building.latitude <= max_lat,
            models.Building.longitude >= min_lon,
            models.Building.longitude <= max_lon
        )
    ).all()

    organizations = []
    for building in buildings:
        organizations.extend(building.organizations)

    return organizations


def search_organizations_by_name(db: Session, name: str):
    return db.query(models.Organization).filter(
        models.Organization.name.ilike(f"%{name}%")
    ).all()


def get_all_descendant_ids(db: Session, activity_id: int, max_level=3):

    def get_children_ids(parent_id, current_level=1):
        if current_level > max_level:
            return []

        children = db.query(models.Activity).filter(models.Activity.parent_id == parent_id).all()
        child_ids = [child.id for child in children]

        for child in children:
            grandchild_ids = get_children_ids(child.id, current_level + 1)
            child_ids.extend(grandchild_ids)

        return child_ids

    return get_children_ids(activity_id)


def get_buildings(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Building).offset(skip).limit(limit).all()


def get_activities(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Activity).offset(skip).limit(limit).all()


def create_organization(db: Session, organization: schemas.OrganizationCreate):
    db_organization = models.Organization(
        name=organization.name,
        phone_numbers=organization.phone_numbers,
        building_id=organization.building_id
    )
    db.add(db_organization)
    db.commit()
    db.refresh(db_organization)

    # Add activities
    for activity_id in organization.activity_ids:
        activity = db.query(models.Activity).filter(models.Activity.id == activity_id).first()
        if activity:
            db_organization.activities.append(activity)

    db.commit()
    db.refresh(db_organization)
    return db_organization