from flask import Flask, request, jsonify

class InvalidShiftError(Exception):
    pass

class ShiftEntry:
    def __init__(self, hours: float, gross_payout: float, fuel_cost: float) -> None:
        if hours <= 0 or gross_payout < 0 or fuel_cost < 0:
            raise InvalidShiftError("Hours must be > 0; payout and fuel must be >= 0.")
        self.hours = hours
        self.gross_payout = gross_payout
        self.fuel_cost = fuel_cost

    def net_hourly_rate(self) -> float:
        return (self.gross_payout - self.fuel_cost) / self.hours
        
    def summary(self) -> dict:
        return {"Net_hourly_rate" : round(self.net_hourly_rate(), 2), "Hours" : self.hours,"gross_payout": self.gross_payout,"fuel_cost": self.fuel_cost}
        
class PeakShiftEntry(ShiftEntry):
    def __init__(self, hours, gross_payout, fuel_cost = 0, surge_bonus: float = 0.0) -> None:
        super().__init__(hours, gross_payout, fuel_cost)
        if surge_bonus < 0:
            raise InvalidShiftError("Surge bonus cannot be negative.")
        self.surge_bonus = surge_bonus
        
    def net_hourly_rate(self) -> float:
        return (self.gross_payout + self.surge_bonus - self.fuel_cost) / self.hours

app = Flask(__name__)
shifts_logs = []

@app.post("/shifts")
def create_shifts():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be in JSON format"}), 400
    
    try:
        hours = float(data["hours"])
        gross_payout = float(data["gross_payout"])
        fuel_cost = float(data["fuel_cost"])
        surge_bonus = float(data.get("surge_bonus", 0.0))

        if surge_bonus != 0:
            entry = PeakShiftEntry(
                hours=hours,
                gross_payout=gross_payout,
                fuel_cost=fuel_cost,
                surge_bonus=surge_bonus
            )
        else:
            entry = ShiftEntry(
                hours=hours,
                gross_payout=gross_payout,
                fuel_cost=fuel_cost
            )
    except (KeyError, TypeError, ValueError, InvalidShiftError) as e:
        return jsonify({"error": f"Invalid entries {e}"}), 400
    
    record = entry.summary()
    shifts_logs.append(record)
    return jsonify(record), 201


if __name__ == "__main__":
    app.run(debug=True)