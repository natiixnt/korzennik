"""Demo-family endpoint."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..services.demo_tree import seed_demo_tree

router = APIRouter(prefix="/api/demo", tags=["demo"])


@router.post("/seed")
async def seed_demo(db: AsyncSession = Depends(get_db)):
    """Load the fictional Wiśniewski family if it is not already present."""
    return await seed_demo_tree(db)
