"""
Synthetic Indian Railways mock tool executor.
This is for local benchmark testing only; it does not call IRCTC or live railway APIs.
"""
import json
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "mock_db" / "railway_mock_data.json"
DB = json.loads(DB_PATH.read_text(encoding="utf-8"))

def search_trains(from_station: str, to_station: str, travel_date: str):
    matches = []
    for number, train in DB["trains"].items():
        if (train["from_station"] == from_station and train["to_station"] == to_station
                and train["travel_date"] == travel_date):
            matches.append({
                "train_number": number, "train_name": train["name"],
                "departure": train["departure"], "arrival": train["arrival"],
                "duration": train["duration"]
            })
    return {"trains": matches}

def check_availability(train_number: str, travel_date: str, travel_class: str):
    train = DB["trains"].get(str(train_number))
    if not train or train["travel_date"] != travel_date:
        return {"error": "TRAIN_OR_DATE_NOT_FOUND"}
    return {"train_number": str(train_number), "travel_class": travel_class,
            "availability": train["availability"].get(travel_class, "NOT_AVAILABLE_IN_FIXTURE")}

def get_train_fare(train_number: str, travel_date: str, travel_class: str):
    train = DB["trains"].get(str(train_number))
    if not train or train["travel_date"] != travel_date:
        return {"error": "TRAIN_OR_DATE_NOT_FOUND"}
    fare = train["fares"].get(travel_class)
    if fare is None:
        return {"error": "FARE_NOT_AVAILABLE_IN_FIXTURE"}
    return {"train_number": str(train_number), "travel_class": travel_class, "fare_inr": fare}

def get_pnr_status(pnr: str):
    record = DB["pnrs"].get(str(pnr))
    return {"pnr": str(pnr), **record} if record else {"pnr": str(pnr), "status": "NOT_FOUND_IN_FIXTURE"}

def get_station_details(station_code: str):
    station = DB["stations"].get(station_code.upper())
    return {"station_code": station_code.upper(), **station} if station else {"error": "STATION_NOT_FOUND"}

def get_train_schedule(train_number: str):
    train = DB["trains"].get(str(train_number))
    if not train:
        return {"error": "TRAIN_NOT_FOUND"}
    return {"train_number": str(train_number), "train_name": train["name"],
            "route": [train["from_station"], train["to_station"]],
            "departure": train["departure"], "arrival": train["arrival"],
            "duration": train["duration"]}

TOOL_REGISTRY = {
    "search_trains": search_trains,
    "check_availability": check_availability,
    "get_train_fare": get_train_fare,
    "get_pnr_status": get_pnr_status,
    "get_station_details": get_station_details,
    "get_train_schedule": get_train_schedule,
}

def execute_tool(name: str, arguments: dict):
    if name not in TOOL_REGISTRY:
        return {"error": "UNKNOWN_TOOL", "tool": name}
    try:
        return TOOL_REGISTRY[name](**arguments)
    except TypeError as exc:
        return {"error": "INVALID_ARGUMENTS", "detail": str(exc)}
