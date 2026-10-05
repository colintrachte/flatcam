import pytest
from appGUI.design.tokens import (
    LIGHT_TOKENS,
    DARK_TOKENS,
    get_tokens,
    get_token_table,
    calculate_contrast_ratio,
)


def test_token_symmetry():
    light_keys = set(LIGHT_TOKENS.keys())
    dark_keys = set(DARK_TOKENS.keys())
    diff = light_keys.symmetric_difference(dark_keys)
    assert not diff, f"Asymmetric token keys found: {diff}"


def test_token_types_match():
    for key, light_val in LIGHT_TOKENS.items():
        dark_val = DARK_TOKENS[key]
        assert type(light_val) == type(dark_val), f"Type mismatch for token {key}: {type(light_val)} vs {type(dark_val)}"


def test_no_feature_specific_tokens():
    forbidden = ["drill", "milling", "isolation", "gerber", "excellon", "cncjob"]
    for key in LIGHT_TOKENS.keys():
        for f in forbidden:
            assert f not in key.lower(), f"Feature-specific substring '{f}' found in token key '{key}'"


def test_contrast_ratios_wcag_aa():
    # Light theme text_primary on surface_primary >= 4.5
    light_primary_ratio = calculate_contrast_ratio(
        LIGHT_TOKENS["text_primary"], LIGHT_TOKENS["surface_primary"]
    )
    assert light_primary_ratio >= 4.5, f"Light text_primary contrast too low: {light_primary_ratio:.2f}"

    # Dark theme text_primary on surface_primary >= 4.5
    dark_primary_ratio = calculate_contrast_ratio(
        DARK_TOKENS["text_primary"], DARK_TOKENS["surface_primary"]
    )
    assert dark_primary_ratio >= 4.5, f"Dark text_primary contrast too low: {dark_primary_ratio:.2f}"


def test_get_tokens_fallback():
    light = get_tokens("light")
    default = get_tokens("unknown")
    dark = get_tokens("dark")
    assert light == default
    assert dark == DARK_TOKENS
    assert light != dark


def test_get_token_table():
    md = get_token_table("light")
    assert "### Light Theme Tokens" in md
    assert "| `surface_primary` |" in md
