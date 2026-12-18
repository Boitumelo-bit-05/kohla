import csv, io, json, os, random, datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

PLACES_FILE = "data/places.json"
DELIVERIES_FILE = "data/deliveries.json"
PAGES = {
    "/": "web/index.html",
    "/deliveries": "web/deliveries.html",
    "/courier": "web/courier.html",
    "/dashboard": "web/dashboard.html",
}
STATUSES = ["created", "picked_up", "in_transit", "delivered"]
STATIC = {"/style.css": ("web/style.css", "text/css"), "/nav.js": ("web/nav.js", "application/javascript")}
TIME_FORMAT = "%Y-%m-%d %H:%M"

def load(path):
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        return json.load(f)

def save(path, data):
    os.makedirs("data", exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)

def make_code(name, places):
    prefix = "".join(c for c in name.upper() if c.isalpha())[:3].ljust(3, "X")
    while True:
        code = f"{prefix}-{random.randint(1000, 9999)}"
        if code not in places:
            return code

def make_tracking_id(deliveries):
    while True:
        tid = f"KD-{random.randint(100000, 999999)}"
        if tid not in deliveries:
            return tid

def now():
    return datetime.datetime.now().strftime(TIME_FORMAT)

def public(delivery):
    return {k: v for k, v in delivery.items() if k != "pin"}

def trust_info(place, deliveries):
    delivered = sum(1 for d in deliveries.values()
                    if d["place_code"] == place["code"] and d["status"] == "delivered")
    confirmations = place.get("confirmations", 0)
    score = confirmations + 2 * delivered
    if score >= 10:
        label = "Trusted"
    elif score >= 3:
        label = "Verified"
    else:
        label = "New"
    result = dict(place)
    result["confirmations"] = confirmations
    result["corrections"] = place.get("corrections", [])
    result["delivered_count"] = delivered
    result["trust_score"] = score
    result["trust_label"] = label
    return result

def build_stats():
    places = load(PLACES_FILE)
    deliveries = load(DELIVERIES_FILE)
    by_status = {s: 0 for s in STATUSES}
    per_place = {}
    minutes = []
    for d in deliveries.values():
        by_status[d["status"]] += 1
        place = places.get(d["place_code"])
        name = place["name"] if place else d["place_code"]
        per_place[name] = per_place.get(name, 0) + 1
        if d["status"] == "delivered":
            start = datetime.datetime.strptime(d["history"][0]["time"], TIME_FORMAT)
            end = datetime.datetime.strptime(d["history"][-1]["time"], TIME_FORMAT)
            minutes.append((end - start).total_seconds() / 60)
    infos = [trust_info(p, deliveries) for p in places.values()]
    top = sorted(per_place.items(), key=lambda x: x[1], reverse=True)[:10]
    return {
        "total_places": len(places),
        "unverified_places": sum(1 for p in infos if p["trust_label"] == "New"),
        "total_deliveries": len(deliveries),
        "open_deliveries": len(deliveries) - by_status["delivered"],
        "by_status": by_status,
        "avg_delivery_minutes": round(sum(minutes) / len(minutes), 1) if minutes else None,
        "top_places": [{"name": n, "deliveries": c} for n, c in top],
    }

def safe_cell(value):
    text = str(value)
    if text and text[0] in "=+-@":
        return "'" + text
    return text

def deliveries_csv():
    places = load(PLACES_FILE)
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["tracking_id", "place_code", "place_name", "description",
                     "status", "created", "last_update"])
    for d in load(DELIVERIES_FILE).values():
        p = places.get(d["place_code"])
        writer.writerow([safe_cell(d["id"]), safe_cell(d["place_code"]),
                         safe_cell(p["name"] if p else ""), safe_cell(d["description"]),
                         d["status"], d["history"][0]["time"], d["history"][-1]["time"]])
    return out.getvalue().encode()

class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, obj):
        body = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_page(self, path):
        with open(path, "rb") as f:
            body = f.read()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_csv(self, body, filename):
        self.send_response(200)
        self.send_header("Content-Type", "text/csv")
        self.send_header("Content-Disposition", f"attachment; filename={filename}")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            if length == 0:
                return {}
            return json.loads(self.rfile.read(length))
        except ValueError:
            return None

    def do_GET(self):
        url = urlparse(self.path)
        if url.path in PAGES:
            return self.send_page(PAGES[url.path])
        if url.path in STATIC:
            path, kind = STATIC[url.path]
            with open(path, "rb") as f:
                body = f.read()
            self.send_response(200)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            return self.wfile.write(body)

        if url.path == "/api/places":
            deliveries = load(DELIVERIES_FILE)
            places = load(PLACES_FILE)
            return self.send_json(200, [trust_info(p, deliveries) for p in places.values()])

        if url.path == "/api/stats":
            return self.send_json(200, build_stats())

        if url.path == "/api/export/deliveries.csv":
            return self.send_csv(deliveries_csv(), "deliveries.csv")

        if url.path.startswith("/places/"):
            places = load(PLACES_FILE)
            code = url.path.split("/")[-1].upper()
            if code in places:
                return self.send_json(200, trust_info(places[code], load(DELIVERIES_FILE)))
            return self.send_json(404, {"error": "Code not found"})

        if url.path == "/search":
            places = load(PLACES_FILE)
            deliveries = load(DELIVERIES_FILE)
            q = parse_qs(url.query).get("q", [""])[0].lower()
            results = [trust_info(p, deliveries) for p in places.values()
                       if q and q in (p["name"] + " " + p["landmarks"]).lower()]
            return self.send_json(200, results)

        if url.path == "/api/deliveries":
            show_all = "all" in parse_qs(url.query)
            deliveries = load(DELIVERIES_FILE)
            places = load(PLACES_FILE)
            jobs = []
            for d in deliveries.values():
                if show_all or d["status"] != "delivered":
                    item = public(d)
                    item["place"] = places.get(d["place_code"])
                    jobs.append(item)
            return self.send_json(200, jobs)

        if url.path.startswith("/api/deliveries/"):
            deliveries = load(DELIVERIES_FILE)
            tid = url.path.split("/")[-1].upper()
            if tid not in deliveries:
                return self.send_json(404, {"error": "Tracking ID not found"})
            d = public(deliveries[tid])
            d["place"] = load(PLACES_FILE).get(d["place_code"])
            return self.send_json(200, d)

        self.send_json(404, {"error": "Not found"})

    def do_POST(self):
        url = urlparse(self.path)
        data = self.read_json()
        if data is None:
            return self.send_json(400, {"error": "Invalid request"})

        if url.path == "/places":
            try:
                name = data["name"].strip()
                landmarks = data["landmarks"].strip()
                lat = float(data["lat"])
                lng = float(data["lng"])
            except (KeyError, ValueError):
                return self.send_json(400, {"error": "Need name, landmarks, lat, lng"})
            if not name or not landmarks:
                return self.send_json(400, {"error": "Name and landmarks required"})
            places = load(PLACES_FILE)
            code = make_code(name, places)
            places[code] = {"code": code, "name": name, "landmarks": landmarks,
                            "lat": lat, "lng": lng, "confirmations": 0, "corrections": []}
            save(PLACES_FILE, places)
            return self.send_json(201, places[code])

        if url.path == "/api/deliveries":
            place_code = str(data.get("place_code", "")).strip().upper()
            description = str(data.get("description", "")).strip()
            if place_code not in load(PLACES_FILE):
                return self.send_json(400, {"error": "Unknown Kohla code"})
            if not description:
                return self.send_json(400, {"error": "Description required"})
            deliveries = load(DELIVERIES_FILE)
            tid = make_tracking_id(deliveries)
            deliveries[tid] = {
                "id": tid, "place_code": place_code, "description": description,
                "status": "created", "pin": str(random.randint(1000, 9999)),
                "history": [{"status": "created", "time": now()}]
            }
            save(DELIVERIES_FILE, deliveries)
            return self.send_json(201, deliveries[tid])

        parts = url.path.split("/")

        if len(parts) == 5 and parts[1] == "api" and parts[2] == "places" \
                and parts[4] in ("confirm", "correct"):
            places = load(PLACES_FILE)
            code = parts[3].upper()
            if code not in places:
                return self.send_json(404, {"error": "Code not found"})
            p = places[code]
            if parts[4] == "confirm":
                p["confirmations"] = p.get("confirmations", 0) + 1
            else:
                note = str(data.get("note", "")).strip()[:200]
                if not note:
                    return self.send_json(400, {"error": "Write what is wrong"})
                p.setdefault("corrections", []).append({"note": note, "time": now()})
            save(PLACES_FILE, places)
            return self.send_json(200, trust_info(p, load(DELIVERIES_FILE)))

        if len(parts) == 5 and parts[1] == "api" and parts[2] == "deliveries" \
                and parts[4] == "status":
            deliveries = load(DELIVERIES_FILE)
            tid = parts[3].upper()
            if tid not in deliveries:
                return self.send_json(404, {"error": "Tracking ID not found"})
            d = deliveries[tid]
            new_status = data.get("status")
            idx = STATUSES.index(d["status"])
            if idx + 1 >= len(STATUSES):
                return self.send_json(400, {"error": "Already delivered"})
            if new_status != STATUSES[idx + 1]:
                return self.send_json(400, {"error": "Next status must be " + STATUSES[idx + 1]})
            if new_status == "delivered" and str(data.get("pin", "")) != d["pin"]:
                return self.send_json(403, {"error": "Wrong PIN"})
            d["status"] = new_status
            d["history"].append({"status": new_status, "time": now()})
            save(DELIVERIES_FILE, deliveries)
            return self.send_json(200, public(d))

        self.send_json(404, {"error": "Not found"})

if __name__ == "__main__":
    print("Kohla running at http://localhost:8000")
    HTTPServer(("", 8000), Handler).serve_forever()