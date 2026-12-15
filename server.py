import json, os, random
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

DATA_FILE = "data/places.json"

def load():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE) as f:
        return json.load(f)

def save(places):
    os.makedirs("data", exist_ok=True)
    with open(DATA_FILE, "w") as f:
        json.dump(places, f, indent=2)

def make_code(name, places):
    prefix = "".join(c for c in name.upper() if c.isalpha())[:3].ljust(3, "X")
    while True:
        code = f"{prefix}-{random.randint(1000, 9999)}"
        if code not in places:
            return code

class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, obj):
        body = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)
        places = load()
        if url.path == "/":
            with open("web/index.html", "rb") as f:
                body = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif url.path.startswith("/places/"):
            code = url.path.split("/")[-1].upper()
            if code in places:
                self.send_json(200, places[code])
            else:
                self.send_json(404, {"error": "Code not found"})
        elif url.path == "/search":
            q = parse_qs(url.query).get("q", [""])[0].lower()
            results = [p for p in places.values()
                       if q and q in (p["name"] + " " + p["landmarks"]).lower()]
            self.send_json(200, results)
        else:
            self.send_json(404, {"error": "Not found"})

    def do_POST(self):
        if self.path != "/places":
            return self.send_json(404, {"error": "Not found"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length))
            name = data["name"].strip()
            landmarks = data["landmarks"].strip()
            lat = float(data["lat"])
            lng = float(data["lng"])
        except (KeyError, ValueError, json.JSONDecodeError):
            return self.send_json(400, {"error": "Need name, landmarks, lat, lng"})
        if not name or not landmarks:
            return self.send_json(400, {"error": "Name and landmarks required"})
        places = load()
        code = make_code(name, places)
        places[code] = {"code": code, "name": name, "landmarks": landmarks,
                        "lat": lat, "lng": lng}
        save(places)
        self.send_json(201, places[code])

if __name__ == "__main__":
    print("Kohla running at http://localhost:8000")
    HTTPServer(("", 8000), Handler).serve_forever()