#!/bin/sh
set -e

cd "$(dirname -- "$0")"

# Ubuntu packages

sudo apt-get install -y \
	libfreetype6 \
	libfreetype6-dev \
	libgeos-dev \
	libpng-dev \
	libspatialindex-dev \
	python3-dev \
	python3-venv \
	python3-tk


# ################################
# Python packages

# Use the same Python packages as Windows, including the optional OR-Tools
# optimizer. Keep pip out of the system interpreter.
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
