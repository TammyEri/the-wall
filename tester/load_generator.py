import urllib.request
import urllib.error
import os 
import time
from concurrent.futures import ThreadPoolExecutor

url = os.getenv("WALL_WEB_URL")
if not url:
    raise ValueError("WALL_WEB_URL is not set")
def send_request():
    try:
        request = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.status
    except (urllib.error.URLError, TimeoutError) as error:
        print(f"Request failed: {error}")
        return None

successful_requests = 0
failed_requests = 0
start_time = time.monotonic()

with ThreadPoolExecutor(max_workers=8) as executor:
    while time.monotonic() - start_time < 60:

        remaining_time = 60 - (time.monotonic() - start_time)

        if remaining_time <= 0:
            break

        futures = [
            executor.submit(send_request)
            for _ in range(4)
        ]

        for future in futures:
            status_code = future.result()

            if status_code and 200 <= status_code < 300:
                successful_requests += 1
                print(f"Request sent to {url}, Status Code: {status_code}")
            else:
                failed_requests += 1
                print(f"Request to {url} failed.")

print("Load test completed!")
print(f"Successful requests: {successful_requests}")
print(f"Failed requests: {failed_requests}")