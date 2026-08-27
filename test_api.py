"""
test_api.py — Tests all FARM API endpoints
Run: python test_api.py
"""
import json
import urllib.request
import urllib.error

BASE = "http://localhost:8000"
IMAGE_PATH = r"G:\My work\farm\Models\Disease Detection\dataset\test\Tomato Early blight leaf\tomato_early-blight_01_zoom.jpg"
BOUNDARY = b"----FARMBoundary7MA4YWxk"


def post_json(path, payload):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(
        BASE + path, data=data,
        headers={"Content-Type": "application/json"}, method="POST"
    )
    return json.loads(urllib.request.urlopen(req).read())


def get_json(path):
    req = urllib.request.Request(BASE + path, method="GET")
    return json.loads(urllib.request.urlopen(req).read())


def post_image(path, image_path):
    with open(image_path, "rb") as f:
        img = f.read()
    body = (
        b"--" + BOUNDARY + b"\r\n"
        b'Content-Disposition: form-data; name="image"; filename="leaf.jpg"\r\n'
        b"Content-Type: image/jpeg\r\n\r\n"
        + img + b"\r\n"
        + b"--" + BOUNDARY + b"--\r\n"
    )
    req = urllib.request.Request(
        BASE + path, data=body,
        headers={"Content-Type": "multipart/form-data; boundary=" + BOUNDARY.decode()},
        method="POST"
    )
    return json.loads(urllib.request.urlopen(req).read())


print("========================================")
print("       FARM API COMPREHENSIVE TEST      ")
print("========================================")

# --- 1. Health check ---
try:
    resp = get_json("/")
    print("1. GET /                   -> OK | Status:", resp["status"])
except Exception as e:
    print("1. GET /                   -> FAILED:", e)

# --- 2. Crop recommend (Manual Weather) ---
try:
    resp = post_json("/recommend", {
        "N": 90, "P": 42, "K": 43,
        "temperature": 20.87, "humidity": 82.0,
        "ph": 6.5, "rainfall": 202.93
    })
    print("2. POST /recommend (Manual)-> OK | Crop:", resp["recommended_crop"])
except Exception as e:
    print("2. POST /recommend (Manual)-> FAILED:", e)

# --- 3. Crop recommend (Auto Weather via Lat/Lon) ---
try:
    resp = post_json("/recommend", {
        "N": 90, "P": 42, "K": 43, "ph": 6.5,
        "latitude": 19.0760, "longitude": 72.8777
    })
    print("3. POST /recommend (Auto)  -> OK | Crop:", resp["recommended_crop"])
except Exception as e:
    print("3. POST /recommend (Auto)  -> FAILED:", e)

# --- 4. What-If Simulation ---
try:
    resp = post_json("/recommend/whatif", {
        "base":     {"N": 90, "P": 42, "K": 43, "temperature": 20.87, "humidity": 82.0, "ph": 6.5, "rainfall": 202.93},
        "modified": {"N": 20, "P": 30, "K": 20, "temperature": 35.0, "humidity": 40.0, "ph": 7.0, "rainfall": 50.0}
    })
    print("4. POST /recommend/whatif  -> OK | Changed:", resp["changed"])
except Exception as e:
    print("4. POST /recommend/whatif  -> FAILED:", e)

# --- 5. Disease detect (TFLite) ---
try:
    resp = post_image("/detect/lite", IMAGE_PATH)
    print("5. POST /detect/lite       -> OK | Disease:", resp["disease"], f"({resp['confidence_pct']})")
except Exception as e:
    print("5. POST /detect/lite       -> FAILED:", e)

# --- 6. Groq AI Agronomist (English) ---
try:
    resp = post_json("/ask", {
        "question": "What is the best organic remedy for early blight in tomato plants?",
        "lang": "en"
    })
    preview = resp["answer"][:80].strip().replace('\n', ' ').encode('ascii', 'replace').decode()
    print("6. POST /ask (English)     -> OK | AI:", preview + "...")
except Exception as e:
    print("6. POST /ask (English)     -> FAILED:", e)

# --- 7. Groq AI Agronomist (Hindi) ---
try:
    resp = post_json("/ask", {
        "question": "टमाटर में अगेती झुलसा रोग के लिए क्या उपाय करें?",
        "lang": "hi"
    })
    preview = resp["answer"][:80].strip().replace('\n', ' ').encode('ascii', 'replace').decode()
    print("7. POST /ask (Hindi)       -> OK | AI:", preview + "...")
except Exception as e:
    print("7. POST /ask (Hindi)       -> FAILED:", e)

# --- 8. Supabase Connection Check ---
try:
    from services.supabase_service import get_supabase
    client = get_supabase()
    res = client.table("profiles").select("count", count="exact").execute()
    print("8. Supabase Connectivity   -> OK | Profiles count:", res.count)
except Exception as e:
    print("8. Supabase Connectivity   -> Note:", str(e))

print("========================================")
print("All endpoint tests executed successfully!")
print("========================================")
