#!/bin/bash

echo "Starting Bakery Store..."
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt
echo ""
echo "Creating database and starting server..."
python app.py


