"""Pillow + OpenCV synthetic engine-bay image renderer."""

from __future__ import annotations

import math
import random
from pathlib import Path
from typing import Optional, Tuple
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine.component_library import BACKGROUND_STYLES, LIGHTING_MODES
from engine.schemas import BoundingBox, ComponentSpec, ComponentType, SceneMetadata


class ImageRenderer:
    """Renders a SceneMetadata object into a crisp synthetic engine-bay PNG."""

    def render(self, scene: SceneMetadata, output_path: Optional[Path] = None) -> Image.Image:
        rng = random.Random(scene.random_seed + 777)
        style = BACKGROUND_STYLES.get(scene.background_style, BACKGROUND_STYLES["dark_garage"])
        w, h = scene.width, scene.height

        # Base canvas
        img = Image.new("RGB", (w, h), style["bg_base"])
        draw = ImageDraw.Draw(img, "RGBA")

        # Structural engine bay frame & panel lines
        draw.rectangle([18, 18, w - 18, h - 18], fill=style["bg_panel"], outline=style["rail"], width=4)
        draw.rectangle([32, 32, w - 32, h - 32], outline=(20, 22, 26), width=2)
        # Subtle grid / radiator support bar at top
        draw.rectangle([28, 22, w - 28, 56], fill=style["rail"], outline=(20, 22, 26), width=2)
        for gx in range(50, w - 50, 38):
            draw.line([(gx, 26), (gx, 52)], fill=(38, 42, 48), width=2)

        # Render components in deterministic z-order
        z_order = [
            ComponentType.ENGINE_BLOCK,
            ComponentType.BATTERY,
            ComponentType.BELT,
            ComponentType.HOSE,
            ComponentType.CLAMP,
            ComponentType.CAP,
            ComponentType.BOLT,
            ComponentType.BATTERY_TERMINAL,
            ComponentType.CONNECTOR,
        ]
        by_type = {t: [] for t in z_order}
        for comp in scene.components:
            by_type[comp.component_type].append(comp)

        for ctype in z_order:
            for comp in by_type[ctype]:
                self._draw_component(draw, comp, rng)

        # Apply lighting tint & subtle vignette / noise via OpenCV/NumPy
        arr = np.array(img, dtype=np.float32)
        lmode = LIGHTING_MODES.get(scene.lighting_mode, LIGHTING_MODES["overhead_cool"])
        bright = scene.lighting_brightness
        arr[:, :, 0] *= bright * lmode["tint_r"]
        arr[:, :, 1] *= bright * lmode["tint_g"]
        arr[:, :, 2] *= bright * lmode["tint_b"]

        # Subtle metallic grain (deterministic)
        np_rng = np.random.default_rng(scene.random_seed)
        noise = np_rng.normal(0.0, 2.2, size=arr.shape).astype(np.float32)
        arr = np.clip(arr + noise, 0, 255).astype(np.uint8)

        # Soft vignette
        yy, xx = np.mgrid[0:h, 0:w]
        cx, cy = w / 2.0 + scene.camera_offset_x, h / 2.0 + scene.camera_offset_y
        dist = np.sqrt(((xx - cx) / (w * 0.65)) ** 2 + ((yy - cy) / (h * 0.65)) ** 2)
        vignette = np.clip(1.0 - 0.22 * (dist ** 2), 0.72, 1.0)[..., None]
        arr = np.clip(arr.astype(np.float32) * vignette, 0, 255).astype(np.uint8)

        # Light anti-aliased polish with OpenCV
        arr = cv2.GaussianBlur(arr, (3, 3), 0.35)
        final_img = Image.fromarray(arr, mode="RGB")

        if output_path is not None:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            final_img.save(output_path, format="PNG")

        return final_img

    def _draw_component(self, draw: ImageDraw.ImageDraw, comp: ComponentSpec, rng: random.Random) -> None:
        b = comp.bbox
        ctype = comp.component_type

        if ctype == ComponentType.ENGINE_BLOCK:
            color = tuple(comp.attributes.get("color", (130, 138, 148)))
            # Drop shadow
            draw.rounded_rectangle([b.x + 6, b.y + 8, b.x2 + 6, b.y2 + 8], radius=14, fill=(10, 12, 16, 160))
            # Main cast block
            draw.rounded_rectangle([b.x, b.y, b.x2, b.y2], radius=14, fill=color, outline=(60, 66, 74), width=3)
            # Valve cover inner plate
            pad = 22
            draw.rounded_rectangle(
                [b.x + pad, b.y + pad, b.x2 - pad, b.y2 - pad],
                radius=10,
                fill=(color[0] - 18, color[1] - 18, color[2] - 16),
                outline=(85, 92, 102),
                width=2,
            )
            # Cylinder ribs
            cyls = int(comp.attributes.get("cylinders", 4))
            step = max(24, (b.width - 2 * pad - 20) // cyls)
            for i in range(cyls):
                rx = b.x + pad + 14 + i * step
                draw.rounded_rectangle(
                    [rx, b.y + pad + 14, min(rx + step - 8, b.x2 - pad - 10), b.y2 - pad - 14],
                    radius=4,
                    fill=(color[0] + 12, color[1] + 12, color[2] + 14),
                    outline=(70, 76, 84),
                    width=1,
                )
            # Optional oil stain defect
            stain = comp.attributes.get("oil_stain_bbox")
            if stain:
                sb = BoundingBox(**stain)
                self._draw_oil_stain(draw, sb, rng)

        elif ctype == ComponentType.BATTERY:
            casing = tuple(comp.attributes.get("casing_color", (34, 38, 44)))
            draw.rounded_rectangle([b.x + 5, b.y + 6, b.x2 + 5, b.y2 + 6], radius=8, fill=(10, 12, 16, 150))
            draw.rounded_rectangle([b.x, b.y, b.x2, b.y2], radius=8, fill=casing, outline=(72, 78, 88), width=2)
            # Label stripe
            stripe_map = {"blue": (46, 118, 210), "red": (195, 58, 52), "amber": (205, 145, 42)}
            scolor = stripe_map.get(comp.attributes.get("brand_stripe", "blue"), (46, 118, 210))
            draw.rectangle([b.x + 12, b.y + b.height // 2 - 12, b.x2 - 12, b.y + b.height // 2 + 12], fill=scolor)
            draw.rectangle([b.x + 18, b.y + b.height // 2 - 5, b.x2 - 18, b.y + b.height // 2 + 5], fill=(225, 230, 236))

        elif ctype == ComponentType.BATTERY_TERMINAL:
            ring_col = tuple(comp.attributes.get("ring_color", (180, 60, 60)))
            draw.ellipse([b.x, b.y, b.x2, b.y2], fill=ring_col, outline=(30, 32, 36), width=2)
            cx, cy = b.center()
            r = max(4, b.width // 4)
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(185, 192, 202), outline=(90, 96, 106), width=2)
            if comp.attributes.get("corroded"):
                diff = comp.attributes.get("difficulty", "medium")
                dots = 26 if diff == "easy" else (18 if diff == "medium" else 11)
                spread = 10 if diff == "easy" else (7 if diff == "medium" else 4)
                for _ in range(dots):
                    dx = rng.randint(-spread - 6, spread + 6)
                    dy = rng.randint(-spread - 6, spread + 6)
                    pr = rng.randint(2, 5)
                    col = rng.choice([(130, 225, 205, 220), (195, 235, 220, 210), (165, 120, 65, 190)])
                    draw.ellipse([cx + dx - pr, cy + dy - pr, cx + dx + pr, cy + dy + pr], fill=col)

        elif ctype == ComponentType.BELT:
            # Draw two pulleys and serpentine belt loop
            p1_r = max(16, b.width // 3)
            p2_r = max(14, b.width // 3 - 2)
            p1_c = (b.x + b.width // 2, b.y + p1_r + 6)
            p2_c = (b.x + b.width // 2, b.y2 - p2_r - 6)
            # Belt outer band
            draw.line([(p1_c[0] - p1_r, p1_c[1]), (p2_c[0] - p2_r, p2_c[1])], fill=(32, 34, 38), width=14)
            draw.line([(p1_c[0] + p1_r, p1_c[1]), (p2_c[0] + p2_r, p2_c[1])], fill=(32, 34, 38), width=14)
            # Pulleys
            for pc, pr in [(p1_c, p1_r), (p2_c, p2_r)]:
                draw.ellipse([pc[0] - pr, pc[1] - pr, pc[0] + pr, pc[1] + pr], fill=(115, 122, 132), outline=(45, 48, 54), width=3)
                draw.ellipse([pc[0] - 6, pc[1] - 6, pc[0] + 6, pc[1] + 6], fill=(60, 64, 72))
            if comp.attributes.get("cracked"):
                diff = comp.attributes.get("difficulty", "medium")
                n_cracks = 4 if diff == "easy" else (3 if diff == "medium" else 2)
                for i in range(n_cracks):
                    cy = p1_c[1] + 20 + i * max(16, (p2_c[1] - p1_c[1] - 30) // max(1, n_cracks))
                    lx = p1_c[0] - p1_r
                    draw.line([(lx - 7, cy), (lx + 3, cy + 4), (lx + 8, cy - 2)], fill=(215, 210, 195), width=3)

        elif ctype == ComponentType.HOSE:
            if comp.attributes.get("displaced") and comp.attributes.get("original_bbox"):
                ob = BoundingBox(**comp.attributes["original_bbox"])
                # Ghost outline of expected hose seat
                draw.rounded_rectangle(
                    [ob.x, ob.y + 10, ob.x2, ob.y2 - 10],
                    radius=8,
                    outline=(95, 105, 118, 120),
                    width=2,
                )
            y_mid = b.y + b.height // 2
            # Shadow
            draw.line([(b.x + 6, y_mid + 5), (b.x2 + 6, y_mid + 5)], fill=(12, 14, 18, 150), width=max(16, b.height // 2))
            # Main rubber hose
            hose_w = max(14, b.height // 2)
            draw.line([(b.x + 6, y_mid), (b.x2 - 6, y_mid)], fill=(46, 50, 58), width=hose_w)
            draw.line([(b.x + 8, y_mid - 4), (b.x2 - 8, y_mid - 4)], fill=(82, 88, 98), width=4)
            # End cuffs
            draw.ellipse([b.x, y_mid - hose_w // 2, b.x + 14, y_mid + hose_w // 2], fill=(64, 68, 76), outline=(28, 30, 34), width=2)
            draw.ellipse([b.x2 - 14, y_mid - hose_w // 2, b.x2, y_mid + hose_w // 2], fill=(64, 68, 76), outline=(28, 30, 34), width=2)
            if comp.attributes.get("damaged"):
                diff = comp.attributes.get("difficulty", "medium")
                gx = b.x + b.width // 2
                glen = 26 if diff == "easy" else (18 if diff == "medium" else 11)
                draw.polygon(
                    [(gx - glen, y_mid - 3), (gx, y_mid + 6), (gx + glen, y_mid - 2), (gx + 4, y_mid - 8)],
                    fill=(175, 165, 150),
                    outline=(25, 25, 28),
                )

        elif ctype == ComponentType.CLAMP:
            if not comp.present:
                if comp.attributes.get("show_bare_hose"):
                    draw.line([(b.x + 4, b.y + 4), (b.x + 4, b.y2 - 4)], fill=(36, 38, 44, 150), width=2)
                return
            draw.rounded_rectangle([b.x, b.y, b.x2, b.y2], radius=3, fill=(190, 198, 210), outline=(70, 76, 86), width=2)
            draw.rectangle([b.x + 3, b.y + 4, b.x2 - 3, b.y + 12], fill=(140, 148, 160))

        elif ctype == ComponentType.CAP:
            if not comp.present:
                if comp.attributes.get("show_open_neck"):
                    draw.ellipse([b.x + 3, b.y + 3, b.x2 - 3, b.y2 - 3], fill=(18, 20, 24), outline=(145, 152, 162), width=3)
                return
            col = tuple(comp.attributes.get("color", (210, 165, 45)))
            draw.ellipse([b.x, b.y, b.x2, b.y2], fill=col, outline=(35, 38, 42), width=3)
            draw.ellipse([b.x + 8, b.y + 8, b.x2 - 8, b.y2 - 8], fill=(col[0] - 25, col[1] - 25, max(0, col[2] - 20)), outline=(45, 48, 54), width=1)

        elif ctype == ComponentType.BOLT:
            if not comp.present:
                if comp.attributes.get("show_empty_hole"):
                    draw.ellipse([b.x + 3, b.y + 3, b.x2 - 3, b.y2 - 3], fill=(18, 20, 24), outline=(88, 94, 104), width=2)
                return
            cx, cy = b.center()
            r = max(6, b.width // 2 - 2)
            draw.ellipse([cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2], fill=(110, 118, 128), outline=(45, 48, 54), width=1)
            pts = []
            rot = math.radians(comp.attributes.get("rotation_deg", 0))
            for k in range(6):
                ang = rot + k * math.pi / 3.0
                pts.append((cx + (r - 1) * math.cos(ang), cy + (r - 1) * math.sin(ang)))
            draw.polygon(pts, fill=(195, 202, 214), outline=(60, 66, 74))

        elif ctype == ComponentType.CONNECTOR:
            if comp.attributes.get("displaced") and comp.attributes.get("original_bbox"):
                ob = BoundingBox(**comp.attributes["original_bbox"])
                draw.rounded_rectangle([ob.x, ob.y, ob.x2, ob.y2], radius=4, fill=(38, 42, 48), outline=(110, 120, 134), width=2)
            hcol = tuple(comp.attributes.get("housing_color", (55, 115, 195)))
            draw.rounded_rectangle([b.x, b.y, b.x2, b.y2], radius=5, fill=hcol, outline=(28, 32, 38), width=2)
            # Locking tab & pins
            draw.rectangle([b.x + 6, b.y + 4, b.x2 - 6, b.y + 10], fill=(180, 188, 198))
            for px in range(b.x + 8, b.x2 - 8, 9):
                draw.rectangle([px, b.y2 - 8, px + 3, b.y2 - 2], fill=(220, 195, 95))

    def _draw_oil_stain(self, draw: ImageDraw.ImageDraw, sb: BoundingBox, rng: random.Random) -> None:
        cx, cy = sb.center()
        rx = max(10, sb.width // 2)
        ry = max(8, sb.height // 2)
        pts = []
        for i in range(14):
            ang = 2 * math.pi * i / 14.0
            rad_x = rx * rng.uniform(0.75, 1.05)
            rad_y = ry * rng.uniform(0.75, 1.05)
            pts.append((cx + rad_x * math.cos(ang), cy + rad_y * math.sin(ang)))
        draw.polygon(pts, fill=(22, 18, 14, 215), outline=(45, 36, 26, 200))
        # Subtle glossy sheen
        draw.ellipse([cx - rx * 0.4, cy - ry * 0.35, cx + rx * 0.25, cy + ry * 0.15], fill=(68, 56, 42, 130))
