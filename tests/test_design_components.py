import pytest
from appGUI.qt import QtWidgets, QtCore
from appGUI.design.components import (
    SectionCard,
    ActionButton,
    FieldRow,
    StatusBadge,
    EmptyState,
)


@pytest.fixture(scope="session")
def qapp():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


def test_section_card_accessibility_and_density(qapp):
    card = SectionCard(title="Isolation Settings", density="comfortable", theme="dark")
    assert card.accessibleName() == "Isolation Settings"
    assert card.header_label is not None
    assert card.header_label.text() == "Isolation Settings"

    # Switch density and theme
    card.apply_theme("light", density="compact")
    assert card.density == "compact"
    assert card.theme == "light"


def test_action_button_variants_and_accessible_name(qapp):
    btn_primary = ActionButton("Generate", variant="primary", density="comfortable", theme="dark")
    assert btn_primary.accessibleName() == "Generate"
    assert btn_primary.variant == "primary"

    btn_danger = ActionButton("Delete", variant="danger", density="compact", theme="light")
    assert btn_danger.accessibleName() == "Delete"
    assert btn_danger.variant == "danger"

    btn_ghost = ActionButton("Cancel", variant="ghost", density="comfortable", theme="dark")
    assert btn_ghost.variant == "ghost"


def test_field_row_buddy_linking_and_accessibility(qapp):
    spin = QtWidgets.QDoubleSpinBox()
    row = FieldRow("Cut Z", spin, unit_text="mm", density="comfortable", theme="dark")

    assert row.accessibleName() == "Cut Z"
    # Verify accessible buddy relationship: screen readers link label to control
    assert row.label.buddy() is spin
    assert row.unit_label is not None
    assert row.unit_label.text() == "mm"

    # Test density switch
    row.apply_theme("light", density="compact")
    assert row.density == "compact"


def test_status_badge_semantic_states(qapp):
    badge_ok = StatusBadge("Ready", status="success", theme="dark")
    assert badge_ok.accessibleName() == "Status: Ready"
    assert badge_ok.status == "success"

    badge_err = StatusBadge("Failed", status="danger", theme="light")
    assert badge_err.accessibleName() == "Status: Failed"
    assert badge_err.status == "danger"

    badge_warn = StatusBadge("Review", status="warning", theme="dark")
    assert badge_warn.status == "warning"


def test_empty_state_rendering_and_action(qapp):
    clicked = []
    empty = EmptyState(
        title="No Tools Configured",
        description="Add a cutting tool to begin calculating toolpaths.",
        action_text="Add Tool",
        on_action=lambda: clicked.append(True),
        theme="dark"
    )

    assert "No Tools Configured" in empty.accessibleName()
    assert empty.action_btn is not None
    assert empty.action_btn.text() == "Add Tool"

    # Simulate button click
    empty.action_btn.click()
    assert clicked == [True]

    # Switch theme
    empty.apply_theme("light")
    assert empty.theme == "light"
