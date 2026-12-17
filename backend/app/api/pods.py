
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models.pod import Pod
from app.schemas.pod import PodCreate, PodUpdate, PodResponse


router = APIRouter(
    prefix="/api/pods",
    tags=["Pod Management"]
)


# Create a new pod
@router.post(
    "/",
    response_model=PodResponse,
    status_code=status.HTTP_201_CREATED
)
def create_pod(
    pod_data: PodCreate,
    db: Session = Depends(get_db)
):
    new_pod = Pod(
        name=pod_data.name,
        code=pod_data.code,
        description=pod_data.description
    )

    db.add(new_pod)

    try:
        db.commit()
        db.refresh(new_pod)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A pod with this name or code already exists."
        )

    return new_pod


# Get all pods
@router.get("/", response_model=list[PodResponse])
def get_all_pods(db: Session = Depends(get_db)):
    return db.query(Pod).order_by(Pod.id).all()


# Get one pod by ID
@router.get("/{pod_id}", response_model=PodResponse)
def get_pod(pod_id: int, db: Session = Depends(get_db)):
    pod = db.query(Pod).filter(Pod.id == pod_id).first()

    if pod is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pod not found."
        )

    return pod


# Update pod details
@router.patch("/{pod_id}", response_model=PodResponse)
def update_pod(
    pod_id: int,
    pod_data: PodUpdate,
    db: Session = Depends(get_db)
):
    pod = db.query(Pod).filter(Pod.id == pod_id).first()

    if pod is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pod not found."
        )

    update_data = pod_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(pod, field, value)

    try:
        db.commit()
        db.refresh(pod)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A pod with this name or code already exists."
        )

    return pod
