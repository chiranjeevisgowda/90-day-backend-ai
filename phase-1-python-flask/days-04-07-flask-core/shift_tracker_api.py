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
        
class PeakShiftEntry(ShiftEntry):
    def __init__(self, hours, gross_payout, fuel_cost = 0, surge_bonus: float = 0.0) -> None:
        super().__init__(hours, gross_payout, fuel_cost)
        if surge_bonus < 0:
            raise InvalidShiftError("Surge bonus cannot be negative.")
        self.surge_bonus = surge_bonus
        
    def net_hourly_rate(self) -> float:
        return (self.gross_payout + self.surge_bonus - self.fuel_cost) / self.hours

app = Flask(__name__)
shifts_logs: dict[int, dict] = {}
next_id: int = 1

@app.post("/shifts")
def create_shifts():
    global next_id
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be in JSON format"}), 400
    
    try:
        hours = float(data["hours"])
        gross_payout = float(data["gross_payout"])
        fuel_cost = float(data["fuel_cost"])
        surge_bonus = float(data.get("surge_bonus") or 0.0)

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
    
    record = {
    "hours": entry.hours,
    "gross_payout": entry.gross_payout,
    "fuel_cost": entry.fuel_cost,
    "surge_bonus": getattr(entry, "surge_bonus", 0),
    "net_hourly_rate": round(entry.net_hourly_rate(), 2)
    }
    shift_id = next_id
    shifts_logs[shift_id] = record
    next_id += 1
    return jsonify({"id": shift_id, "record": record}), 201

@app.get("/shifts/<int:shift_id>")
def records(shift_id):
    if shift_id not in shifts_logs:
        return jsonify({"error": "Shift ID not found"}), 404
    
    return jsonify({"id": shift_id, "record": shifts_logs[shift_id]}), 200



if __name__ == "__main__":
    app.run(debug=True)