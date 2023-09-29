import os
import time
import requests
import logging
import hashlib
from bs4 import BeautifulSoup
from urllib.parse import urlparse

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Define the base URL for the static assets
base_url = "http://static1.squarespace.com/static"

# Define the local directory to save the assets
local_dir = "assets"

# Create the local directory if it doesn't exist
os.makedirs(local_dir, exist_ok=True)

# Define headers to mimic a browser
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3"
}

# Iterate over all files in the www.olgasladkova.cz directory
for root, dirs, files in os.walk("www.olgasladkova.cz"):
    for file in files:
        if file.endswith(".html"):
            file_path = os.path.join(root, file)
            logging.info(f"Processing file: {file_path}")
            with open(file_path, "r") as html_file:
                soup = BeautifulSoup(html_file, "html.parser")

                # Find all images, scripts, link, meta and a tags
                for tag in soup.find_all(["img", "script", "link", "meta", "a", "span"]):
                    url = tag.get("src") or tag.get("href") or tag.get("content") or tag.get("data-asset-url")

                    if url and base_url in url:
                        # Use a hash of the URL as the filename
                        filename = hashlib.md5(url.encode()).hexdigest()

                        # Add the appropriate file extension based on the content type
                        response = requests.head(url, headers=headers)
                        content_type = response.headers['content-type']
                        if 'image/jpeg' in content_type:
                            filename += '.jpg'
                        elif 'image/png' in content_type:
                            filename += '.png'
                        elif 'text/css' in content_type:
                            filename += '.css'
                        elif 'application/javascript' in content_type:
                            filename += '.js'

                        local_path = os.path.join(local_dir, filename)

                        # Check if the file already exists
                        if os.path.exists(local_path):
                            logging.info(f"File already exists. Skipped downloading: {url}")
                        else:
                            # Download the asset
                            while True:
                                response = requests.get(url, headers=headers)
                                if response.status_code == 429:
                                    logging.warning("Rate limit exceeded. Sleeping for 60 seconds.")
                                    time.sleep(60)
                                    continue
                                break

                            with open(local_path, "wb") as asset_file:
                                asset_file.write(response.content)
                            logging.info(f"Downloaded asset: {url} to {local_path}")

                        # Replace the URL with the local version
                        local_url = os.path.join(local_dir, filename)
                        if tag.name == "img":
                            tag["src"] = local_url
                        elif tag.name == "meta":
                            tag["content"] = local_url
                        elif tag.name == "span" and "data-asset-url" in tag.attrs:
                            tag["data-asset-url"] = local_url
                        else:
                            if "href" in tag.attrs:
                                tag["href"] = local_url
                            if "src" in tag.attrs:
                                tag["src"] = local_url

            # Save the modified HTML file
            with open(file_path, "w") as html_file:
                html_file.write(str(soup))
            logging.info(f"Saved modified HTML file: {file_path}")