from pydantic import BaseModel


class Statistics(BaseModel):
    total_prs: int
    open_prs: int
    merged_prs: int
    assignments_per_user: dict[str, int]


# ===========================================================


class StatisticsResponse(BaseModel):
    stats: Statistics
