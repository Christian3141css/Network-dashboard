#!/bin/bash
# Download IEEE OUI database for MAC vendor lookup

OUI_URL="http://standards-oui.ieee.org/oui/oui.txt"
OUI_FILE="data/oui.txt"

echo "Downloading IEEE OUI database..."
mkdir -p data
curl -o "$OUI_FILE" "$OUI_URL" || wget -O "$OUI_FILE" "$OUI_URL"

if [ -f "$OUI_FILE" ]; then
    echo "OUI database downloaded successfully: $OUI_FILE"
    wc -l "$OUI_FILE"
else
    echo "ERROR: Failed to download OUI database"
    exit 1
fi
