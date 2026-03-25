#!/bin/bash

echo "Starting Abyss chatbot server..."

export PYTHONPATH="$PWD"/../../
fastapi run launch_fastapi_server.py