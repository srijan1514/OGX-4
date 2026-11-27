#!/usr/bin/env bash
set -e

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
cd "$DIR"

echo "====================================================================="
echo "Starting VYRO-X Platform Services (Ports 8000, 8001, 8002, 5173)"
echo "Human Intelligence. Agent Evolution. • Work with AI. Stay in Control."
echo "====================================================================="

export PYTHONPATH="$DIR:${PYTHONPATH:-}"

python3 run_servers.py
