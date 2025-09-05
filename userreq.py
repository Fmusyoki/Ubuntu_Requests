
import os
import hashlib
from urllib.parse import urlparse
import requests

def get_filename_from_url(url):
    """Extract filename from URL or return a default one."""
    parsed_url = urlparse(url)
    filename = os.path.basename(parsed_url.path)
    return filename if filename else "downloaded_image.jpg"

def hash_content(content):
    """Generate a SHA256 hash for the content to check duplicates."""
    return hashlib.sha256(content).hexdigest()

def fetch_image(url, saved_hashes):
    """Download and save an image if valid and not a duplicate."""
    try:
        response = requests.get(url, timeout=10, stream=True)
        response.raise_for_status()

        # Check headers for safety
        content_type = response.headers.get("Content-Type", "")
        content_length = response.headers.get("Content-Length", "0")

        if "image" not in content_type.lower():
            print(f"✗ Skipped {url} (Not an image)")
            return

        if int(content_length) > 10 * 1024 * 1024:
            print(f"✗ Skipped {url} (File too large)")
            return

        #Download
        content = response.content
        file_hash = hash_content(content)

        if file_hash in saved_hashes:
            print(f"✗ Skipped duplicate image from {url}")
            return

        #filename
        filename = get_filename_from_url(url)
        filepath = os.path.join("Fetched_Images", filename)
        base, ext = os.path.splitext(filename)
        counter = 1
        while os.path.exists(filepath):
            filepath = os.path.join("Fetched_Images", f"{base}_{counter}{ext}")
            counter += 1

        # Save image
        with open(filepath, "wb") as f:
            f.write(content)

        saved_hashes.add(file_hash)
        print(f"✓ Successfully fetched: {filename}")
        print(f"✓ Saved to {filepath}")

    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error for {url}: {e}")
    except Exception as e:
        print(f"✗ Error handling {url}: {e}")

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")

    # Input multiple URLs
    urls = input("Please enter image URLs (separate with spaces or commas): ")
    urls = [u.strip() for u in urls.replace(",", " ").split() if u.strip()]

    # Create directory
    os.makedirs("Fetched_Images", exist_ok=True)

    # Track downloaded hashes to prevent duplicates
    saved_hashes = set()

    for url in urls:
        fetch_image(url, saved_hashes)

    print("\nConnection strengthened. Community enriched.")

if __name__ == "__main__":
    main()
