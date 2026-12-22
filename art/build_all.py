"""Rebuild every pixel-art SVG in assets/pixel (header, icons, project scenes).
Usage: python art/build_all.py   (from the repository root or the art folder)"""
import glob
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(HERE)
for script in ["header.py", "icons.py"] + sorted(glob.glob("scene_*.py")):
    runpy.run_path(script, run_name="__main__")
