#!/bin/sh
# Publish the Food Scout website to Vercel.
# The engine lives in ../scout.py; this copies it next to the web function first.
set -e
cd "$(dirname "$0")"
cp ../scout.py api/_scout.py
vercel deploy --prod --yes
