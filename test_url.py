import requests
from io import BytesIO
from PIL import Image

url = "https://upload.wikimedia.org/wikipedia/commons/2/24/Moon_full_moon.jpg"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/117.0.0.0 Safari/537.36"
}
response = requests.get(url, headers=headers)
print("Status code:", response.status_code)
print("Content-Type:", response.headers.get('Content-Type'))
print("First 100 bytes of content:", response.content[:100])

try:
    img = Image.open(BytesIO(response.content)).convert("L")
    print("Image loaded successfully, size:", img.size)
except Exception as e:
    print("Error loading image:", e)
