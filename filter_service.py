# Filter Microservice
#
# Listens on tcp://*:5558 for ZeroMQ REQ/REP requests.
#
# Supported actions:
#   "filter_trails" : return the subset of trails that match the criteria.
#   "list_trails"   : return all trails (no filtering).
#
# Run with: python3 filter_service.py

import json
import zmq


PORT = 5558


# The four PNW trails this microservice knows about. In a fuller system
# this list would be loaded from a database or other microservice; for
# this sprint it's hardcoded so the filter can run standalone.
TRAILS = [
    {
        "id": 1,
        "name": "Dog Mountain",
        "region": "WA",
        "distance_mi": 6.9,
        "elevation_gain_ft": 2800,
        "difficulty": "Moderate",
        "permit_required": True,
    },
    {
        "id": 2,
        "name": "Mirror Lake",
        "region": "OR",
        "distance_mi": 4.1,
        "elevation_gain_ft": 700,
        "difficulty": "Easy",
        "permit_required": False,
    },
    {
        "id": 3,
        "name": "Enchantments Core",
        "region": "WA",
        "distance_mi": 18.0,
        "elevation_gain_ft": 4500,
        "difficulty": "Hard",
        "permit_required": True,
    },
    {
        "id": 4,
        "name": "Hoh River Trail",
        "region": "WA",
        "distance_mi": 17.3,
        "elevation_gain_ft": 500,
        "difficulty": "Moderate",
        "permit_required": True,
    },
]


# Supported filter keys. The microservice silently ignores any other keys.
SUPPORTED_FILTERS = {
    "region", "difficulty", "permit_required",
    "max_distance_mi", "min_distance_mi",
    "max_elevation_gain_ft", "min_elevation_gain_ft",
}


# Apply one trail against the criteria dict. Returns True if it matches all.
def matches(trail, criteria):
    if "region" in criteria and trail["region"] != criteria["region"]:
        return False
    if "difficulty" in criteria and trail["difficulty"] != criteria["difficulty"]:
        return False
    if "permit_required" in criteria and trail["permit_required"] != criteria["permit_required"]:
        return False
    if "max_distance_mi" in criteria and trail["distance_mi"] > criteria["max_distance_mi"]:
        return False
    if "min_distance_mi" in criteria and trail["distance_mi"] < criteria["min_distance_mi"]:
        return False
    if "max_elevation_gain_ft" in criteria and trail["elevation_gain_ft"] > criteria["max_elevation_gain_ft"]:
        return False
    if "min_elevation_gain_ft" in criteria and trail["elevation_gain_ft"] < criteria["min_elevation_gain_ft"]:
        return False
    return True


# Build the response for a filter_trails request.
def handle_filter_trails(criteria):
    if not isinstance(criteria, dict):
        return {"error": "criteria must be a JSON object"}

    # Note any unsupported keys but don't fail; just inform the caller.
    unsupported = [k for k in criteria.keys() if k not in SUPPORTED_FILTERS]

    matched = [t for t in TRAILS if matches(t, criteria)]
    response = {
        "criteria": criteria,
        "match_count": len(matched),
        "trails": matched,
    }
    if unsupported:
        response["ignored_keys"] = unsupported
    return response


# Build the response for a list_trails request.
def handle_list_trails():
    return {
        "match_count": len(TRAILS),
        "trails": TRAILS,
    }


# Parse one JSON request and produce one JSON response.
def handle_request(raw_request):
    try:
        req = json.loads(raw_request)
    except json.JSONDecodeError:
        return json.dumps({"error": "request was not valid JSON"})

    if not isinstance(req, dict):
        return json.dumps({"error": "request must be a JSON object"})

    action = req.get("action")

    if action == "filter_trails":
        criteria = req.get("criteria", {})
        return json.dumps(handle_filter_trails(criteria))

    if action == "list_trails":
        return json.dumps(handle_list_trails())

    return json.dumps({
        "error": f"unsupported action '{action}'; supported actions are "
                 f"'filter_trails' and 'list_trails'"
    })


# Main server loop.
def main():
    context = zmq.Context()
    socket = context.socket(zmq.REP)
    socket.bind(f"tcp://*:{PORT}")
    print(f"[filter] Listening on tcp://*:{PORT}")

    try:
        while True:
            raw = socket.recv_string()
            print(f"[filter] Received: {raw}")
            response = handle_request(raw)
            print(f"[filter] Replying: {response}")
            socket.send_string(response)
    except KeyboardInterrupt:
        print()
        print("[filter] Shutting down.")
    finally:
        socket.close()
        context.term()


if __name__ == "__main__":
    main()