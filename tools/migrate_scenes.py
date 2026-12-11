#!/usr/bin/env python3
"""Copy your existing 18 scenes from /config/www/outfit_scenes into the new naming scheme.

Usage: python3 tools/migrate_scenes.py /config/www/outfit_scenes custom_components/outfit/scenes
Still to draw by hand: scene_02_hot_rain.svg, scene_15_v_cold_rain.svg
"""
import shutil
import sys
from pathlib import Path

# old file (YAML-era, 'frost' = below 0, 'icefrost' = <= -6)  ->  new file
MAPPING = {
    "scene_02_hot_cloudy.svg": "scene_01_hot_cloudy.svg",
    "scene_01_hot_sun.svg": "scene_03_hot_sun.svg",
    "scene_04_warm_cloudy.svg": "scene_04_warm_cloudy.svg",
    "scene_05_warm_rain.svg": "scene_05_warm_rain.svg",
    "scene_03_warm_sun.svg": "scene_06_warm_sun.svg",
    "scene_07_cool_cloudy.svg": "scene_07_cool_cloudy.svg",
    "scene_08_cool_rain.svg": "scene_08_cool_rain.svg",
    "scene_06_cool_sun.svg": "scene_09_cool_sun.svg",
    "scene_10_cold_cloudy.svg": "scene_10_cold_cloudy.svg",
    "scene_11_cold_rain.svg": "scene_11_cold_rain.svg",
    "scene_12_cold_snow.svg": "scene_12_cold_snow.svg",
    "scene_09_cold_sun.svg": "scene_13_cold_sun.svg",
    "scene_14_frost_cloudy.svg": "scene_14_v_cold_cloudy.svg",
    "scene_15_frost_snow.svg": "scene_16_v_cold_snow.svg",
    "scene_13_frost_sun.svg": "scene_17_v_cold_sun.svg",
    "scene_17_icefrost_cloudy.svg": "scene_18_frost_cloudy.svg",
    "scene_18_icefrost_snow.svg": "scene_19_frost_snow.svg",
    "scene_16_icefrost_sun.svg": "scene_20_frost_sun.svg",
}

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
dst.mkdir(parents=True, exist_ok=True)
for old, new in MAPPING.items():
    if (src / old).exists():
        shutil.copy(src / old, dst / new)
        print(f"ok      {old} -> {new}")
    else:
        print(f"MISSING {old}")
