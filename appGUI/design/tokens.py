"""
Semantic design tokens for FlatCAM.

Provides consistent typed values for color, typography, spacing, radius,
and density across light and dark themes.
"""

from typing import Dict, Any
import math


def _hex_to_rgb(hex_code: str):
    hex_code = hex_code.lstrip("#")
    if len(hex_code) == 3:
        hex_code = "".join(c * 2 for c in hex_code)
    return tuple(int(hex_code[i:i + 2], 16) for i in (0, 2, 4))


def _relative_luminance(rgb):
    def channel_lum(val):
        v = val / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4

    r, g, b = (_hex_to_rgb(rgb) if isinstance(rgb, str) else rgb)
    return 0.2126 * channel_lum(r) + 0.7152 * channel_lum(g) + 0.0722 * channel_lum(b)


def calculate_contrast_ratio(hex1: str, hex2: str) -> float:
    """Calculate the relative luminance contrast ratio between two hex colors (1.0 to 21.0)."""
    l1 = _relative_luminance(hex1)
    l2 = _relative_luminance(hex2)
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


LIGHT_TOKENS: Dict[str, Any] = {
    # Surfaces
    "surface_primary": "#ffffff",
    "surface_secondary": "#f3f4f6",
    "surface_tertiary": "#e5e7eb",
    "surface_overlay": "rgba(0, 0, 0, 0.4)",
    # Text
    "text_primary": "#1f2937",
    "text_secondary": "#4b5563",
    "text_muted": "#6b7280",
    "text_inverse": "#ffffff",
    # Borders
    "border_subtle": "#e5e7eb",
    "border_default": "#d1d5db",
    "border_strong": "#9ca3af",
    # Accent & Focus
    "accent_primary": "#2563eb",
    "accent_hover": "#1d4ed8",
    "accent_active": "#1e40af",
    "focus_ring": "#3b82f6",
    # Status / Feedback
    "success": "#16a34a",
    "success_surface": "#f0fdf4",
    "success_text": "#15803d",
    "warning": "#d97706",
    "warning_surface": "#fffbeb",
    "warning_text": "#b45309",
    "danger": "#dc2626",
    "danger_surface": "#fef2f2",
    "danger_text": "#b91c1c",
    "info": "#0284c7",
    "info_surface": "#f0f9ff",
    "info_text": "#0369a1",
    # Spacing
    "space_2xs": 2,
    "space_xs": 4,
    "space_sm": 8,
    "space_md": 12,
    "space_lg": 16,
    "space_xl": 24,
    # Radius
    "radius_none": 0,
    "radius_sm": 2,
    "radius_md": 4,
    "radius_lg": 8,
    "radius_full": 9999,
    # Typography
    "font_family_sans": "Segoe UI, -apple-system, BlinkMacSystemFont, Roboto, sans-serif",
    "font_family_mono": "Consolas, SFMono-Regular, Menlo, Monaco, monospace",
    "font_size_xs": 10,
    "font_size_sm": 11,
    "font_size_md": 12,
    "font_size_lg": 14,
    "font_size_xl": 16,
    "font_weight_normal": 400,
    "font_weight_medium": 500,
    "font_weight_bold": 700,
    # Density / Sizing
    "row_height_compact": 22,
    "row_height_comfortable": 28,
    "touch_target_min": 24,
}

DARK_TOKENS: Dict[str, Any] = {
    # Surfaces
    "surface_primary": "#18181b",
    "surface_secondary": "#27272a",
    "surface_tertiary": "#3f3f46",
    "surface_overlay": "rgba(0, 0, 0, 0.7)",
    # Text
    "text_primary": "#f4f4f5",
    "text_secondary": "#a1a1aa",
    "text_muted": "#71717a",
    "text_inverse": "#18181b",
    # Borders
    "border_subtle": "#27272a",
    "border_default": "#3f3f46",
    "border_strong": "#52525b",
    # Accent & Focus
    "accent_primary": "#3b82f6",
    "accent_hover": "#60a5fa",
    "accent_active": "#93c5fd",
    "focus_ring": "#60a5fa",
    # Status / Feedback
    "success": "#22c55e",
    "success_surface": "#052e16",
    "success_text": "#86efac",
    "warning": "#f59e0b",
    "warning_surface": "#451a03",
    "warning_text": "#fcd34d",
    "danger": "#ef4444",
    "danger_surface": "#450a0a",
    "danger_text": "#fca5a5",
    "info": "#38bdf8",
    "info_surface": "#082f49",
    "info_text": "#7dd3fc",
    # Spacing
    "space_2xs": 2,
    "space_xs": 4,
    "space_sm": 8,
    "space_md": 12,
    "space_lg": 16,
    "space_xl": 24,
    # Radius
    "radius_none": 0,
    "radius_sm": 2,
    "radius_md": 4,
    "radius_lg": 8,
    "radius_full": 9999,
    # Typography
    "font_family_sans": "Segoe UI, -apple-system, BlinkMacSystemFont, Roboto, sans-serif",
    "font_family_mono": "Consolas, SFMono-Regular, Menlo, Monaco, monospace",
    "font_size_xs": 10,
    "font_size_sm": 11,
    "font_size_md": 12,
    "font_size_lg": 14,
    "font_size_xl": 16,
    "font_weight_normal": 400,
    "font_weight_medium": 500,
    "font_weight_bold": 700,
    # Density / Sizing
    "row_height_compact": 22,
    "row_height_comfortable": 28,
    "touch_target_min": 24,
}


def get_tokens(theme: str = "light") -> Dict[str, Any]:
    """Return dictionary of design tokens for the specified theme."""
    if theme.lower() in ("dark", "dark_theme"):
        return DARK_TOKENS.copy()
    return LIGHT_TOKENS.copy()


def get_token(name: str, theme: str = "dark", default: Any = None) -> Any:
    """Return a single token value by name for the specified theme."""
    tokens = get_tokens(theme)
    return tokens.get(name, default)


def get_token_table(theme: str = "light") -> str:
    """Generate a Markdown table documenting the token values for a theme."""
    tokens = get_tokens(theme)
    lines = [
        f"### {theme.capitalize()} Theme Tokens",
        "",
        "| Token | Value | Type |",
        "|---|---|---|",
    ]
    for key, value in sorted(tokens.items()):
        val_type = type(value).__name__
        lines.append(f"| `{key}` | `{value}` | {val_type} |")
    return "\n".join(lines)
