import pytest

from json import loads
from pathlib import Path
from m_car_api.objects import APIReturn, VehicleReturn, parse_vehicles_payload


@pytest.fixture(scope="session")
def vehicle_json_path() -> Path:
    return Path(__file__).parent / "vehicle_return.json"


@pytest.fixture(scope="session")
def vehicle_json(vehicle_json_path: str) -> str:
    with open(vehicle_json_path) as f:
        return f.read()


def test_vehicle_check(vehicle_json: str):
    result = parse_vehicles_payload(loads(vehicle_json))
    assert isinstance(result, APIReturn)
    assert isinstance(result.data, VehicleReturn)
    first_vehicle = result.data.vehicles[0]
    first_vehicle.id == 10326
    first_vehicle.license_plate == "B-MS 4309"


def test_vehicle_check_with_missing_and_null_fields(vehicle_json: str):
    payload = loads(vehicle_json)
    response = payload["Data"]["response"]
    for key in (
        "SpecialAirportRate",
        "SpecialAirportRate_E",
        "SpecialAirportRate_2",
        "SpecialAirportRate_E_2",
        "UsesPPC",
        "CurrentSubscription",
        "JSONCityAreas",
        "CityAreasTimestamp",
        "AdditionalInfo",
    ):
        response.pop(key, None)
    for vehicle in payload["Data"]["vehicles"]:
        for key in (
            "RentalPrice_discounted",
            "ParkingPrice_discounted",
            "JSONVehicleBanner",
        ):
            vehicle.pop(key, None)
        vehicle["FVDPrice"] = None
        vehicle["UnknownNewField"] = "ignored"

    result = parse_vehicles_payload(payload)
    first_vehicle = result.data.vehicles[0]
    assert len(result.data.vehicles) == len(payload["Data"]["vehicles"])
    assert first_vehicle.fvd_price is None
    assert first_vehicle.rental_price.discounted is False
    assert first_vehicle.parking_price.discounted is False
    assert result.data.response is not None
    assert result.data.response.uses_ppc is None


def test_vehicle_check_with_minimal_vehicle():
    payload = {
        "Result": "OK",
        "Data": {
            "response": {"Result": "OK"},
            "vehicles": [
                {
                    "idVehicle": 1,
                    "idCity": "HAM",
                    "LicensePlate": "HH-AB 123",
                    "VehicleSize": "M",
                    "isElectric": True,
                    "Latitude": 53.5,
                    "Longitude": 10.0,
                    "idVehicleStatus": "DEPLOYED_FOR_RENTAL",
                }
            ],
        },
    }
    result = parse_vehicles_payload(payload)
    vehicle = result.data.vehicles[0]
    assert vehicle.license_plate == "HH-AB 123"
    assert vehicle.city_to_city_options is None
    assert vehicle.json_vehicle_damages == []
    assert vehicle.rental_price.price is None
