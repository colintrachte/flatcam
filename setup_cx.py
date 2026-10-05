from cx_Freeze import setup, Executable
import sys
import os

# Files and directories that must ship with the application
include_files = [
    ("assets/",         "assets/"),
    ("config/",         "config/"),
    ("descartes/",      "descartes/"),
    ("libs/",           "libs/"),
    ("locale/",         "locale/"),
    ("preprocessors/",  "preprocessors/"),
    ("tclCommands/",    "tclCommands/"),
    ("appCommon/",      "appCommon/"),
    ("appEditors/",     "appEditors/"),
    ("appGUI/",         "appGUI/"),
    ("appHandlers/",    "appHandlers/"),
    ("appObjects/",     "appObjects/"),
    ("appParsers/",     "appParsers/"),
    ("appPlugins/",     "appPlugins/"),
]

build_exe_options = {
    "packages": [
        "PyQt6",
        "vispy",
        "vispy.app.backends._pyqt6",
        "shapely",
        "numpy",
        "matplotlib",
        "simplejson",
        "ezdxf",
        "rtree",
        "reportlab",
        "pikepdf",
        "qrcode",
        "pyserial",
        "lxml",
        "svg.path",
        "svglib",
        "fontTools",
        "freetype",
        "dill",
        "darkdetect",
        "ortools",
    ],
    "includes": [
        "vispy.app.backends._pyqt6",
    ],
    "excludes": [
        "tkinter",
        "unittest",
        "email",
    ],
    "include_files": include_files,
    "include_msvcr": True,   # bundle VC++ runtime DLLs
    "build_exe": "dist/FlatCAM",
}

base = "Win32GUI" if sys.platform == "win32" else None

setup(
    name="FlatCAM Evo Beta",
    version="8.996",
    description="2D post-processing for PCB manufacturing",
    options={"build_exe": build_exe_options},
    executables=[
        Executable(
            "flatcam.py",
            base=base,
            target_name="FlatCAM.exe",
            icon="assets/resources/flatcam_icon256.ico",
        )
    ],
)
