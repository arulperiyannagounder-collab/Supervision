"""Deterministic synthetic automotive engine-bay scene generator."""

from __future__ import annotations

import random
from typing import List
from engine.component_library import (
    BACKGROUND_STYLES,
    COMPONENT_DISPLAY_NAMES,
    LAYOUT_TEMPLATES,
    LIGHTING_MODES,
)
from engine.schemas import (
    BoundingBox,
    ComponentSpec,
    ComponentType,
    SceneMetadata,
)


def _clamp_bbox(x: int, y: int, w: int, h: int, img_w: int, img_h: int) -> BoundingBox:
    w = max(12, min(w, img_w - 4))
    h = max(12, min(h, img_h - 4))
    x = max(4, min(x, img_w - w - 4))
    y = max(4, min(y, img_h - h - 4))
    return BoundingBox(x=x, y=y, width=w, height=h)


class SceneGenerator:
    """Generates reproducible, visually distinct engine-bay scene layouts."""

    def __init__(self, width: int = 800, height: int = 600) -> None:
        self.width = width
        self.height = height

    def generate_scene(self, scene_id: str, random_seed: int) -> SceneMetadata:
        rng = random.Random(random_seed)

        bg_style = rng.choice(list(BACKGROUND_STYLES.keys()))
        lighting_mode = rng.choice(list(LIGHTING_MODES.keys()))
        layout = rng.choice(LAYOUT_TEMPLATES)

        cam_dx = rng.randint(-18, 18)
        cam_dy = rng.randint(-14, 14)
        scale = round(rng.uniform(0.92, 1.08), 3)
        brightness = round(LIGHTING_MODES[lighting_mode]["brightness"] * rng.uniform(0.95, 1.05), 3)

        components: List[ComponentSpec] = []

        # Layout-driven placement for primary engine block and battery
        if layout in ("transverse_front", "compact_left_battery"):
            eb_x, eb_y = 260 + cam_dx, 140 + cam_dy
            eb_w, eb_h = int(280 * scale), int(230 * scale)
            bat_x, bat_y = 55 + cam_dx, 160 + cam_dy
            bat_w, bat_h = int(145 * scale), int(155 * scale)
            belt_x, belt_y = eb_x + eb_w + 18, eb_y + 25
            belt_w, belt_h = int(115 * scale), int(185 * scale)
        elif layout == "wide_bay_right_battery":
            eb_x, eb_y = 140 + cam_dx, 135 + cam_dy
            eb_w, eb_h = int(285 * scale), int(225 * scale)
            bat_x, bat_y = 585 + cam_dx, 165 + cam_dy
            bat_w, bat_h = int(145 * scale), int(155 * scale)
            belt_x, belt_y = 445 + cam_dx, 160 + cam_dy
            belt_w, belt_h = int(110 * scale), int(180 * scale)
        else:  # longitudinal_center
            eb_x, eb_y = 240 + cam_dx, 110 + cam_dy
            eb_w, eb_h = int(260 * scale), int(270 * scale)
            bat_x, bat_y = 60 + cam_dx, 330 + cam_dy
            bat_w, bat_h = int(145 * scale), int(140 * scale)
            belt_x, belt_y = 540 + cam_dx, 155 + cam_dy
            belt_w, belt_h = int(125 * scale), int(190 * scale)

        # 1. Engine Block
        eb_bbox = _clamp_bbox(eb_x, eb_y, eb_w, eb_h, self.width, self.height)
        eb_color = rng.choice([(135, 142, 152), (118, 125, 136), (148, 152, 160)])
        components.append(
            ComponentSpec(
                component_id="engine_block_1",
                component_type=ComponentType.ENGINE_BLOCK,
                label=COMPONENT_DISPLAY_NAMES[ComponentType.ENGINE_BLOCK],
                bbox=eb_bbox,
                attributes={"color": eb_color, "cylinders": rng.choice([4, 6]), "layout": layout},
            )
        )

        # 2. Battery
        bat_bbox = _clamp_bbox(bat_x, bat_y, bat_w, bat_h, self.width, self.height)
        components.append(
            ComponentSpec(
                component_id="battery_1",
                component_type=ComponentType.BATTERY,
                label=COMPONENT_DISPLAY_NAMES[ComponentType.BATTERY],
                bbox=bat_bbox,
                attributes={"casing_color": rng.choice([(32, 36, 42), (40, 44, 52)]), "brand_stripe": rng.choice(["blue", "red", "amber"])},
            )
        )

        # 3. Battery Terminals (positive & negative)
        term_size = int(28 * scale)
        t_pos_bbox = _clamp_bbox(bat_bbox.x + 20, bat_bbox.y + 18, term_size, term_size, self.width, self.height)
        t_neg_bbox = _clamp_bbox(bat_bbox.x2 - 20 - term_size, bat_bbox.y + 18, term_size, term_size, self.width, self.height)
        components.append(
            ComponentSpec(
                component_id="battery_terminal_pos",
                component_type=ComponentType.BATTERY_TERMINAL,
                label="positive battery terminal",
                bbox=t_pos_bbox,
                attributes={"polarity": "positive", "ring_color": (190, 55, 55)},
            )
        )
        components.append(
            ComponentSpec(
                component_id="battery_terminal_neg",
                component_type=ComponentType.BATTERY_TERMINAL,
                label="negative battery terminal",
                bbox=t_neg_bbox,
                attributes={"polarity": "negative", "ring_color": (90, 98, 110)},
            )
        )

        # 4. Drive Belt
        belt_bbox = _clamp_bbox(belt_x, belt_y, belt_w, belt_h, self.width, self.height)
        components.append(
            ComponentSpec(
                component_id="belt_1",
                component_type=ComponentType.BELT,
                label=COMPONENT_DISPLAY_NAMES[ComponentType.BELT],
                bbox=belt_bbox,
                attributes={"color": (38, 40, 45), "ribs": 4},
            )
        )

        # 5. Filler Cap on Engine Block
        cap_size = int(42 * scale)
        cap_x = eb_bbox.x + rng.randint(25, max(26, eb_bbox.width - cap_size - 25))
        cap_y = eb_bbox.y + rng.randint(22, 48)
        cap_bbox = _clamp_bbox(cap_x, cap_y, cap_size, cap_size, self.width, self.height)
        components.append(
            ComponentSpec(
                component_id="cap_1",
                component_type=ComponentType.CAP,
                label=COMPONENT_DISPLAY_NAMES[ComponentType.CAP],
                bbox=cap_bbox,
                attributes={"color": rng.choice([(210, 165, 45), (50, 54, 62), (185, 60, 50)])},
            )
        )

        # 6. Mounting Bolts (2-4 corners of the engine block)
        bolt_size = max(18, int(20 * scale))
        bolt_offsets = [
            (eb_bbox.x + 12, eb_bbox.y + 12),
            (eb_bbox.x2 - bolt_size - 12, eb_bbox.y + 12),
            (eb_bbox.x + 12, eb_bbox.y2 - bolt_size - 12),
            (eb_bbox.x2 - bolt_size - 12, eb_bbox.y2 - bolt_size - 12),
        ]
        for idx, (bx, by) in enumerate(bolt_offsets, start=1):
            b_bbox = _clamp_bbox(bx, by, bolt_size, bolt_size, self.width, self.height)
            components.append(
                ComponentSpec(
                    component_id=f"bolt_{idx}",
                    component_type=ComponentType.BOLT,
                    label=COMPONENT_DISPLAY_NAMES[ComponentType.BOLT],
                    bbox=b_bbox,
                    attributes={"rotation_deg": rng.randint(0, 60)},
                )
            )

        # 7. Coolant Hose (lower or upper routing)
        hose_y = min(self.height - 95, eb_bbox.y2 + 24 + rng.randint(-6, 10))
        hose_x = max(50, eb_bbox.x - 30)
        hose_w = int(210 * scale)
        hose_h = int(46 * scale)
        hose_bbox = _clamp_bbox(hose_x, hose_y, hose_w, hose_h, self.width, self.height)
        components.append(
            ComponentSpec(
                component_id="hose_1",
                component_type=ComponentType.HOSE,
                label=COMPONENT_DISPLAY_NAMES[ComponentType.HOSE],
                bbox=hose_bbox,
                attributes={"color": (45, 48, 54), "curve_dir": rng.choice([-1, 1])},
            )
        )

        # 8. Hose Clamp on the coolant hose
        clamp_w = int(24 * scale)
        clamp_h = hose_bbox.height + 6
        clamp_x = hose_bbox.x + rng.randint(25, 55)
        clamp_bbox = _clamp_bbox(clamp_x, hose_bbox.y - 3, clamp_w, clamp_h, self.width, self.height)
        components.append(
            ComponentSpec(
                component_id="clamp_1",
                component_type=ComponentType.CLAMP,
                label=COMPONENT_DISPLAY_NAMES[ComponentType.CLAMP],
                bbox=clamp_bbox,
                attributes={"color": (195, 202, 212)},
            )
        )

        # 9. Electrical Connector
        conn_w = int(48 * scale)
        conn_h = int(34 * scale)
        conn_x = min(self.width - conn_w - 30, eb_bbox.x2 - 20)
        conn_y = min(self.height - conn_h - 30, eb_bbox.y2 + 28)
        conn_bbox = _clamp_bbox(conn_x, conn_y, conn_w, conn_h, self.width, self.height)
        components.append(
            ComponentSpec(
                component_id="connector_1",
                component_type=ComponentType.CONNECTOR,
                label=COMPONENT_DISPLAY_NAMES[ComponentType.CONNECTOR],
                bbox=conn_bbox,
                attributes={"housing_color": rng.choice([(55, 115, 195), (65, 70, 80)]), "pins": 4},
            )
        )

        return SceneMetadata(
            scene_id=scene_id,
            random_seed=random_seed,
            width=self.width,
            height=self.height,
            background_style=bg_style,
            lighting_mode=lighting_mode,
            lighting_brightness=brightness,
            camera_offset_x=cam_dx,
            camera_offset_y=cam_dy,
            scale_factor=scale,
            components=components,
        )
