import requests

BASE_URL = "http://127.0.0.1:5000"
test_url = "http://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"

print("--- 1. Checking if server is running ---")
res = requests.get(BASE_URL + "/")
print(res.text)

print("\n--- 2. Tracking a real product (Books to Scrape) ---")
res = requests.post(BASE_URL + "/track", json={"url": test_url})
print("Status Code:", res.status_code)
print("Response:", res.text)

print("\n--- 3. Viewing History for Product ID 1 ---")
res = requests.get(BASE_URL + "/history/1")
print("Status Code:", res.status_code)
print("Response:", res.text)

print("\n--- 4. Tracking SAME product again (price unchanged!) ---")
res = requests.post(BASE_URL + "/track", json={"url": test_url})
print("Status Code:", res.status_code)
print("Response:", res.text)

print("\n--- 5. History should still have ONLY 1 record ---")
res = requests.get(BASE_URL + "/history/1")
print("Status Code:", res.status_code)
print("Response:", res.text)