import requests
import json
from datetime import datetime
from zoneinfo import ZoneInfo


class ArrivingTrain:

    def __init__(
        self,
        route,
        destination,
        aimed_arrival_time,
        expected_arrival_time,
        at_stop,
        occupancy_status,
    ):
        self.route = route
        self.destination = destination
        self.aimed_arrival_time = aimed_arrival_time
        self.expected_arrival_time = expected_arrival_time
        self.at_stop = at_stop
        self.occupancy_status = occupancy_status

    def __str__(self):
        now = datetime.now(ZoneInfo("America/Los_Angeles"))
        minutes_until = int((self.expected_arrival_time - now).total_seconds() // 60)
        return f"Route {self.route} to {self.destination} | Time to stop {minutes_until} min"


class MuniStop:
    def __init__(
        self, stop_code, agency="SF", api_token="ba8004cc-d3bf-4346-a59a-93fab08203a7"
    ):
        self.stop_code = stop_code
        self.stop_name = ""
        self.agency = agency
        self.api_token = api_token
        self.trains = []

    def queryStopData(self):
        try:
            # Example usage:
            stop_url = f"http://api.511.org/transit/StopMonitoring?api_key={self.api_token}&agency=SF&stopcode={self.stop_code}&format=json"
            response = requests.get(stop_url)
            response.raise_for_status()  # Raise an exception for HTTP errors (4xx or 5xx)
            data = response.text
            if isinstance(data, bytes):
                data = data.decode("utf-8-sig")
            else:
                data = data.encode().decode("utf-8-sig")
            json_data = json.loads(data)
            return json_data
        except requests.exceptions.RequestException as e:
            print(f"Error making API call: {e}")
            return None

    def populateStopData(self):
        data = self.queryStopData()
        newTrains = []
        if data and data["ServiceDelivery"]["StopMonitoringDelivery"]:
            arrivingTrains = data["ServiceDelivery"]["StopMonitoringDelivery"].get(
                "MonitoredStopVisit", []
            )
            # Parse the JSON data to populate the stops list
            # This is a placeholder; actual parsing logic will depend on the API response structure
            for train in arrivingTrains:
                trainData = train.get("MonitoredVehicleJourney", {})
                arrivalData = trainData.get("MonitoredCall", {})
                route = trainData.get("LineRef")
                destination = trainData.get("DestinationName")
                aimed_arrival_time = arrivalData.get("AimedArrivalTime")
                expected_arrival_time = arrivalData.get("ExpectedArrivalTime")
                at_stop = arrivalData.get("VehicleAtStop")
                occupancy_status = trainData.get("seatsAvailable")
                self.stop_name = arrivalData.get("StopPointName")
                arriving_train = ArrivingTrain(
                    route,
                    destination,
                    self.parse_datetime(aimed_arrival_time),
                    self.parse_datetime(expected_arrival_time),
                    at_stop,
                    occupancy_status,
                )
                newTrains.append(arriving_train)
        else:
            print("No data to populate stop information.")
        self.trains = newTrains
    
    def parse_datetime(self, datetime_str):
        # Parse the string as UTC
        dt_utc = datetime.strptime(datetime_str, "%Y-%m-%dT%H:%M:%SZ")
        dt_utc = dt_utc.replace(tzinfo=ZoneInfo("UTC"))
        # Convert to PST (America/Los_Angeles)
        return dt_utc.astimezone(ZoneInfo("America/Los_Angeles"))

    def __str__(self):
        return f"MuniStop {self.stop_code} - {self.stop_name}\n\nArriving Trains:\n{'\n'.join(map(lambda x: x.__str__(), self.trains))}\n\n"


stop = MuniStop(stop_code="14448")
stop.populateStopData()

print('\n')
print(stop)