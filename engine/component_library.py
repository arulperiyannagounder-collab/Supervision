"""Component library and visual style definitions for synthetic engine-bay scenes."""

from __future__ import annotations

from typing import Dict, List, Tuple
from engine.schemas import ComponentType

BACKGROUND_STYLES: Dict[str, Dict[str, Tuple[int, int, int]]] = {
    "dark_garage": {
        "bg_base": (24, 28, 34),
        "bg_panel": (34, 39, 48),
        "rail": (52, 58, 68),
    },
    "workshop_bay": {
        "bg_base": (30, 34, 40),
        "bg_panel": (42, 47, 56),
        "rail": (64, 70, 82),
    },
    "metallic_frame": {
        "bg_base": (28, 33, 38),
        "bg_panel": (46, 52, 60),
        "rail": (78, 86, 98),
    },
    "carbon_bay": {
        "bg_base": (18, 21, 26),
        "bg_panel": (29, 33, 41),
        "rail": (48, 55, 66),
    },
}

LIGHTING_MODES: Dict[str, Dict[str, float]] = {
    "overhead_cool": {"brightness": 1.0, "tint_r": 0.96, "tint_g": 0.99, "tint_b": 1.04},
    "warm_shop": {"brightness": 0.96, "tint_r": 1.05, "tint_g": 1.00, "tint_b": 0.92},
    "inspection_spot": {"brightness": 1.06, "tint_r": 1.02, "tint_g": 1.02, "tint_b": 1.02},
    "ambient_dim": {"brightness": 0.84, "tint_r": 0.95, "tint_g": 0.97, "tint_b": 1.00},
}

LAYOUT_TEMPLATES: List[str] = [
    "transverse_front",
    "longitudinal_center",
    "compact_left_battery",
    "wide_bay_right_battery",
]

COMPONENT_DISPLAY_NAMES: Dict[ComponentType, str] = {
    ComponentType.ENGINE_BLOCK: "engine block",
    ComponentType.BATTERY: "battery",
    ComponentType.BATTERY_TERMINAL: "battery terminal",
    ComponentType.HOSE: "coolant hose",
    ComponentType.BELT: "drive belt",
    ComponentType.CONNECTOR: "electrical connector",
    ComponentType.CLAMP: "hose clamp",
    ComponentType.CAP: "filler cap",
    ComponentType.BOLT: "mounting bolt",
}

COMPONENT_ALIASES: Dict[ComponentType, List[str]] = {
    ComponentType.ENGINE_BLOCK: ["engine block", "engine", "cylinder head", "valve cover", "block"],
    ComponentType.BATTERY: ["battery", "car battery", "12v battery"],
    ComponentType.BATTERY_TERMINAL: ["battery terminal", "terminal", "battery post", "post", "battery clamp"],
    ComponentType.HOSE: ["hose", "coolant hose", "radiator hose", "pipe", "tube"],
    ComponentType.BELT: ["belt", "drive belt", "serpentine belt", "timing belt", "fan belt"],
    ComponentType.CONNECTOR: ["connector", "electrical connector", "plug", "wiring harness", "harness"],
    ComponentType.CLAMP: ["clamp", "hose clamp", "clip", "band clamp"],
    ComponentType.CAP: ["cap", "filler cap", "oil cap", "coolant cap", "radiator cap"],
    ComponentType.BOLT: ["bolt", "mounting bolt", "fastener", "screw", "nut"],
}
