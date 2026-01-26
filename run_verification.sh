#!/bin/bash
# Quick verification script for the scraper and dashboard

echo "Running database verification..."
python scripts/verify_database.py

echo ""
echo "Running system test..."
python scripts/test_scraper.py
