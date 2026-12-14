#!/bin/bash
set -e

python -m coverage erase
python -m coverage run -m unittest discover -s tests
python -m coverage report -m
