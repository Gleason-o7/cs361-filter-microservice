# Test client for the Filter microservice.
# Start the service first in another terminal:
#     python3 filter_service.py

import json
import zmq


PORT = 5558


def call(label, payload):
    context = zmq.Context()
    socket = context.socket(zmq.REQ)
    socket.connect(f"tcp://localhost:{PORT}")
    print("-" * 62)
    print(label)
    print(f"  SENT     : {json.dumps(payload)}")
    socket.send_string(json.dumps(payload))
    reply = socket.recv_string()
    print(f"  RECEIVED : {reply}")
    print()
    socket.close()
    context.term()


def main():
    print("\n=== FILTER TESTS ===\n")

    call("TEST 1: list all trails",
         {"action": "list_trails"})

    call("TEST 2: filter to Oregon only (expect 1)",
         {"action": "filter_trails",
          "criteria": {"region": "OR"}})

    call("TEST 3: filter to Washington only (expect 3)",
         {"action": "filter_trails",
          "criteria": {"region": "WA"}})

    call("TEST 4: filter to easy trails (expect 1)",
         {"action": "filter_trails",
          "criteria": {"difficulty": "Easy"}})

    call("TEST 5: under 10 miles (expect 2)",
         {"action": "filter_trails",
          "criteria": {"max_distance_mi": 10}})

    call("TEST 6: WA + permit required + under 4000 ft gain (expect 1)",
         {"action": "filter_trails",
          "criteria": {"region": "WA",
                       "permit_required": True,
                       "max_elevation_gain_ft": 4000}})

    call("TEST 7: criteria match nothing (expect empty list)",
         {"action": "filter_trails",
          "criteria": {"difficulty": "Extreme"}})

    call("TEST 8: empty criteria (expect all 4 trails)",
         {"action": "filter_trails",
          "criteria": {}})

    call("TEST 9: criteria contains an unsupported key",
         {"action": "filter_trails",
          "criteria": {"region": "OR", "color": "blue"}})

    call("TEST 10: unsupported action",
         {"action": "make_coffee"})


if __name__ == "__main__":
    main()