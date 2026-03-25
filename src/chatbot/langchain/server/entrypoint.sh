#!/bin/bash

echo "Starting Abyss chatbot server..."

export PYTHONPATH="$PWD"/../../
fastapi run src/api.py