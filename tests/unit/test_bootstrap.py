import pytest

import contracting_hub

pytestmark = pytest.mark.smoke


def test_public_version_matches_project_metadata(pyproject_data: dict[str, object]) -> None:
    assert contracting_hub.__version__ == pyproject_data["project"]["version"]


def test_project_dependencies_are_pinned(pyproject_data: dict[str, object]) -> None:
    project = pyproject_data["project"]
    dependencies = project["dependencies"]

    assert project["requires-python"] == ">=3.14,<3.15"
    assert "sqlmodel==0.0.38" in dependencies
    assert "alembic==1.18.4" in dependencies
    assert not any(dependency.startswith("xian-tech-contracting") for dependency in dependencies)
    assert "xian-tech-linter>=0.7.1,<1" in dependencies
    assert "xian-tech-py>=0.10.0,<1" in dependencies
