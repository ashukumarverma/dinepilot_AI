"""Sanity tests for Phase 0 seed definitions and ORM model metadata."""

from app.db.base import Base
from app.db.models import UserRole  # noqa: F401
from app.db.seed import (
    SEED_BRANCHES,
    SEED_CATEGORIES,
    SEED_MENU_ITEMS,
    SEED_TABLES_TEMPLATE,
)


def test_seed_dataset_meets_phase_0_targets() -> None:
    assert len(SEED_BRANCHES) == 2
    assert len(SEED_TABLES_TEMPLATE) == 15
    assert len(SEED_CATEGORIES) == 5
    assert len(SEED_MENU_ITEMS) >= 25
    # Verify every menu item has a Hindi alias and valid category reference
    category_names = {c[0] for c in SEED_CATEGORIES}
    for item in SEED_MENU_ITEMS:
        assert item[0] in category_names
        assert item[2]  # Hindi name present


def test_orm_metadata_contains_expected_tables() -> None:
    expected = {
        "restaurants",
        "branches",
        "branch_hours",
        "tables",
        "users",
        "menu_categories",
        "menu_items",
        "branch_menu_items",
    }
    assert expected.issubset(set(Base.metadata.tables.keys()))
