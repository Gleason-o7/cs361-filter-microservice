# Filter Microservice

Provides trail filtering for the PNW Trail Planner.

## Run

```bash
pip install pyzmq
python3 filter_service.py
```

Listens on `tcp://*:5558`.

## How to request data

Connect a ZeroMQ REQ socket to `tcp://localhost:5558` and send a JSON string. Supported actions:

### Action: `list_trails`

Return all known trails.

```json
{ "action": "list_trails" }
```

### Action: `filter_trails`

Return the trails that match the given criteria. Criteria is a JSON object with any combination of these keys:

- `region` — `"OR"` or `"WA"`
- `difficulty` — `"Easy"`, `"Moderate"`, or `"Hard"`
- `permit_required` — `true` or `false`
- `min_distance_mi`, `max_distance_mi` — numbers
- `min_elevation_gain_ft`, `max_elevation_gain_ft` — integers

```json
{
  "action": "filter_trails",
  "criteria": { "region": "WA", "max_distance_mi": 10 }
}
```

Empty `criteria` (`{}`) returns all trails.

## How to receive data

**Success:**

```json
{
  "criteria": { "region": "WA", "max_distance_mi": 10 },
  "match_count": 1,
  "trails": [
    {
      "id": 1,
      "name": "Dog Mountain",
      "region": "WA",
      "distance_mi": 6.9,
      "elevation_gain_ft": 2800,
      "difficulty": "Moderate",
      "permit_required": true
    }
  ]
}
```

If the criteria match no trails, `trails` is an empty list and `match_count` is 0.

**Error — invalid request:**

```json
{
  "error": "unsupported action 'make_coffee'; supported actions are 'filter_trails' and 'list_trails'"
}
```

## UML sequence diagram

```mermaid
sequenceDiagram
    participant Client as Client Program
    participant ZMQ as ZeroMQ (port 5558)
    participant Service as Filter Microservice

    Client->>ZMQ: socket.connect("tcp://localhost:5558")
    Client->>ZMQ: socket.send_string(json_request)
    ZMQ->>Service: deliver request
    Service->>Service: parse + dispatch action
    Service->>Service: apply criteria to internal TRAILS list
    Service->>ZMQ: socket.send_string(json_response)
    ZMQ->>Client: deliver response
    Client->>Client: reply = socket.recv_string()
    Client->>Client: json.loads(reply)
```
