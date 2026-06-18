#!/bin/bash

python -m coverage erase
python -m coverage run --source ascii_art -m unittest discover -s tests
python -m coverage report -m
