from pydantic import BaseModel

class DashboardStatsResponse(BaseModel):
    totalUsers: int
    activeUsers: int
    inactiveUsers: int
    suspendedUsers: int
    totalRevenue: float
    planDistribution: dict
