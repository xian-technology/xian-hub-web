import pytest

from contracting_hub.services.developer_kpis import (
    DeveloperKPIServiceError,
    normalize_developer_leaderboard_sort,
)
from contracting_hub.services.developer_leaderboard import (
    normalize_public_developer_leaderboard_sort,
)


def test_deployment_counts_are_not_a_leaderboard_sort():
    with pytest.raises(DeveloperKPIServiceError, match="Leaderboard sort"):
        normalize_developer_leaderboard_sort("deployment_count")
    assert normalize_public_developer_leaderboard_sort("deployment_count").value == "star_total"
