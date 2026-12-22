"""Application metadata shared across modules."""

from urllib.parse import quote, urlencode

APP_NAME = "Xian Hub"
HOME_ROUTE = "/"
BROWSE_ROUTE = "/browse"
DEVELOPER_LEADERBOARD_ROUTE = "/developers"
LOGIN_ROUTE = "/login"
REGISTER_ROUTE = "/register"
PROFILE_SETTINGS_ROUTE = "/settings/profile"
ADMIN_CONTRACTS_ROUTE = "/admin/contracts"
ADMIN_OPERATIONS_ROUTE = "/admin/operations"
ADMIN_CONTRACT_CREATE_ROUTE = "/admin/contracts/new"
ADMIN_CONTRACT_EDIT_ROUTE = "/admin/contracts/[slug]/edit"
ADMIN_CONTRACT_VERSIONS_ROUTE = "/admin/contracts/[slug]/versions"
ADMIN_CONTRACT_RELATIONS_ROUTE = "/admin/contracts/[slug]/relations"
CONTRACT_DETAIL_ROUTE = "/contracts/[slug]"
DEVELOPER_PROFILE_ROUTE = "/developers/[username]"
API_DOCS_ROUTE = "/api/v1/docs"
SITE_URL = "https://xian.technology"
DOCS_URL = "https://docs.xian.technology"
GITHUB_URL = "https://github.com/xian-technology"
HOME_TITLE = "Smart contracts you can read before you run them"
HOME_TAGLINE = "Explore Xian products, standards and reusable smart contracts."


def build_contract_detail_path(
    slug: str,
    *,
    semantic_version: str | None = None,
) -> str:
    """Build the canonical public detail URL for one contract slug."""
    path = f"/contracts/{slug}"
    if semantic_version is None:
        return path

    normalized_version = semantic_version.strip()
    if not normalized_version:
        return path

    return f"{path}?{urlencode({'version': normalized_version})}"


def build_developer_profile_path(username: str | None) -> str:
    """Build the canonical public developer-profile URL for one username."""
    normalized_username = str(username or "").strip().lower().lstrip("@")
    if not normalized_username:
        return DEVELOPER_LEADERBOARD_ROUTE
    return f"/developers/{quote(normalized_username)}"


def build_admin_contract_edit_path(slug: str | None) -> str:
    """Build the canonical admin-editor URL for one contract slug."""
    normalized_slug = str(slug or "").strip().lower()
    if not normalized_slug:
        return ADMIN_CONTRACTS_ROUTE
    return f"/admin/contracts/{quote(normalized_slug)}/edit"


def build_admin_contract_versions_path(slug: str | None) -> str:
    """Build the canonical admin version-manager URL for one contract slug."""
    normalized_slug = str(slug or "").strip().lower()
    if not normalized_slug:
        return ADMIN_CONTRACTS_ROUTE
    return f"/admin/contracts/{quote(normalized_slug)}/versions"


def build_admin_contract_relations_path(slug: str | None) -> str:
    """Build the canonical admin relation-manager URL for one contract slug."""
    normalized_slug = str(slug or "").strip().lower()
    if not normalized_slug:
        return ADMIN_CONTRACTS_ROUTE
    return f"/admin/contracts/{quote(normalized_slug)}/relations"


__all__ = [
    "ADMIN_CONTRACTS_ROUTE",
    "ADMIN_CONTRACT_CREATE_ROUTE",
    "ADMIN_CONTRACT_EDIT_ROUTE",
    "ADMIN_CONTRACT_RELATIONS_ROUTE",
    "ADMIN_OPERATIONS_ROUTE",
    "ADMIN_CONTRACT_VERSIONS_ROUTE",
    "API_DOCS_ROUTE",
    "APP_NAME",
    "BROWSE_ROUTE",
    "CONTRACT_DETAIL_ROUTE",
    "DEVELOPER_PROFILE_ROUTE",
    "DEVELOPER_LEADERBOARD_ROUTE",
    "DOCS_URL",
    "GITHUB_URL",
    "HOME_ROUTE",
    "HOME_TITLE",
    "LOGIN_ROUTE",
    "PROFILE_SETTINGS_ROUTE",
    "REGISTER_ROUTE",
    "SITE_URL",
    "build_admin_contract_edit_path",
    "build_admin_contract_relations_path",
    "build_admin_contract_versions_path",
    "build_developer_profile_path",
    "HOME_TAGLINE",
    "build_contract_detail_path",
]
