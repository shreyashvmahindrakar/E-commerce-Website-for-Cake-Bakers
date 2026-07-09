"""
Test Google Drive image URLs to find working format
"""
import requests

# Test URLs from database
test_urls = [
    'https://drive.google.com/uc?export=view&id=1FbCDTBtA8H4LmPbBodVtiyIgDnQV1rNY',
    'https://drive.google.com/uc?export=view&id=19X6UkriDdffJrA0CASZKFS66YQFp0RlN',
]

print("Testing Google Drive URL formats...")
print("="*60)

for url in test_urls:
    file_id = url.split('id=')[1] if 'id=' in url else None
    
    if not file_id:
        print(f"Could not extract file ID from: {url}")
        continue
    
    print(f"\nFile ID: {file_id}")
    
    # Format 1: Current format (uc?export=view)
    url1 = f"https://drive.google.com/uc?export=view&id={file_id}"
    print(f"Format 1: {url1}")
    try:
        r = requests.get(url1, timeout=5, allow_redirects=True)
        print(f"  Status: {r.status_code}")
        print(f"  Content-Type: {r.headers.get('Content-Type', 'N/A')}")
        print(f"  Final URL: {r.url}")
        if r.status_code == 200 and 'image' in r.headers.get('Content-Type', ''):
            print(f"  [OK] This format works!")
        else:
            print(f"  [FAIL] Not accessible as image")
    except Exception as e:
        print(f"  [ERROR] {e}")
    
    # Format 2: Thumbnail format
    url2 = f"https://drive.google.com/thumbnail?id={file_id}&sz=w1000"
    print(f"\nFormat 2: {url2}")
    try:
        r = requests.get(url2, timeout=5, allow_redirects=True)
        print(f"  Status: {r.status_code}")
        print(f"  Content-Type: {r.headers.get('Content-Type', 'N/A')}")
        if r.status_code == 200 and 'image' in r.headers.get('Content-Type', ''):
            print(f"  [OK] This format works!")
        else:
            print(f"  [FAIL] Not accessible as image")
    except Exception as e:
        print(f"  [ERROR] {e}")
    
    # Format 3: Alternative direct link
    url3 = f"https://drive.google.com/uc?id={file_id}"
    print(f"\nFormat 3: {url3}")
    try:
        r = requests.get(url3, timeout=5, allow_redirects=True)
        print(f"  Status: {r.status_code}")
        print(f"  Content-Type: {r.headers.get('Content-Type', 'N/A')}")
        if r.status_code == 200 and 'image' in r.headers.get('Content-Type', ''):
            print(f"  [OK] This format works!")
        else:
            print(f"  [FAIL] Not accessible as image")
    except Exception as e:
        print(f"  [ERROR] {e}")

print("\n" + "="*60)
print("Note: If all formats fail, the Google Drive files may not be publicly accessible.")
print("Make sure the files are shared with 'Anyone with the link' permission.")

