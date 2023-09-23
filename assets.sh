#!/bin/bash

# Define the base URL for the static assets
base_url="https://static1.squarespace.com/static"

# Define the local directory to save the assets
local_dir="assets"

# Create the local directory if it doesn't exist
mkdir -p $local_dir

# Iterate over all files in the www.olgasladkova.cz directory
for file in www.olgasladkova.cz/*; do
    echo "Processing file $file"
    # Download the assets
    grep -o "${base_url}[^\"']*[^\"']" "$file" | wget -P "$local_dir" -i -

    # Replace the URLs in the file
    sed -i -e "s|$base_url|$local_dir|g" "$file"

    sleep 5
done