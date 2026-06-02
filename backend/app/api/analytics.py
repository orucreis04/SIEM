from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.analytics import DashboardSummary, IpAnalysis
from app.schemas.common import ApiResponse
from app.services.analytics import analyze_ip, dashboard_summary


router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/ip/{ip_address}", response_model=ApiResponse[IpAnalysis])
def ip_analysis(ip_address: str, db: Session = Depends(get_db)) -> ApiResponse[IpAnalysis]:
    return ApiResponse(message="IP analysis generated", data=IpAnalysis(**analyze_ip(db, ip_address)))


@router.get("/summary", response_model=ApiResponse[DashboardSummary])
def summary(db: Session = Depends(get_db)) -> ApiResponse[DashboardSummary]:
    return ApiResponse(message="Dashboard summary generated", data=DashboardSummary(**dashboard_summary(db)))

