import math
from flask import Flask, request, jsonify


class InvalidShiftError(Exception):
    pass


class ShiftEntry:
    def __init__(self, hours: float, gross_payout: float, fuel_cost: float) -> None:
        if hours <= 0 or gross_payout < 0 or fuel_cost < 0:
            raise InvalidShiftError("Hours must be > 0; payout and fuel must be >= 0.")
        self.hours = float(hours)
        self.gross_payout = float(gross_payout)
        self.fuel_cost = float(fuel_cost)

    def net_hourly_rate(self) -> float:
        return (self.gross_payout - self.fuel_cost) / self.hours


class PeakShiftEntry(ShiftEntry):
    def __init__(
        self,
        hours: float,
        gross_payout: float,
        fuel_cost: float = 0.0,
        surge_bonus: float = 0.0,
    ) -> None:
        super().__init__(hours, gross_payout, fuel_cost)
        if surge_bonus < 0:
            raise InvalidShiftError("Surge bonus cannot be negative.")
        self.surge_bonus = float(surge_bonus)

    def net_hourly_rate(self) -> float:
        return (self.gross_payout + self.surge_bonus - self.fuel_cost) / self.hours


app = Flask(__name__)
shifts_logs: dict[int, dict] = {}
next_id: int = 1

ALLOWED_FIELDS = {"hours", "gross_payout", "fuel_cost", "surge_bonus"}


def get_validated_json_body() -> dict:
    """Ensures the body is a non-empty JSON object with no unknown fields."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        raise InvalidShiftError("Request body must be a non-empty JSON object.")

    unknown_fields = set(data.keys()) - ALLOWED_FIELDS
    if unknown_fields:
        formatted = ", ".join(sorted(unknown_fields))
        raise InvalidShiftError(f"Unknown field(s) provided: {formatted}")

    return data


def parse_finite_float(field: str, value: object) -> float:
    """Enforces JSON type and finiteness only; domain rules stay in the model."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise InvalidShiftError(f"'{field}' must be a finite number.")
    return float(value)


def build_shift_record(
    hours: float,
    gross_payout: float,
    fuel_cost: float,
    surge_bonus: float = 0.0,
) -> dict:
    """Instantiates the appropriate domain model (enforcing business rules) and serializes it."""
    if surge_bonus != 0.0:
        entry = PeakShiftEntry(
            hours=hours,
            gross_payout=gross_payout,
            fuel_cost=fuel_cost,
            surge_bonus=surge_bonus,
        )
    else:
        entry = ShiftEntry(
            hours=hours,
            gross_payout=gross_payout,
            fuel_cost=fuel_cost,
        )

    return {
        "hours": entry.hours,
        "gross_payout": entry.gross_payout,
        "fuel_cost": entry.fuel_cost,
        "surge_bonus": float(getattr(entry, "surge_bonus", 0.0)),
        "net_hourly_rate": round(entry.net_hourly_rate(), 2),
    }


@app.post("/shifts")
def create_shift():
    global next_id
    try:
        data = get_validated_json_body()
        hours = parse_finite_float("hours", data["hours"])
        gross_payout = parse_finite_float("gross_payout", data["gross_payout"])
        fuel_cost = parse_finite_float("fuel_cost", data["fuel_cost"])
        surge_bonus = parse_finite_float("surge_bonus", data.get("surge_bonus", 0.0))

        record = build_shift_record(
            hours=hours,
            gross_payout=gross_payout,
            fuel_cost=fuel_cost,
            surge_bonus=surge_bonus,
        )
    except KeyError as e:
        return jsonify({"error": f"Missing required field: {e}"}), 400
    except InvalidShiftError as e:
        return jsonify({"error": str(e)}), 400

    shift_id = next_id
    shifts_logs[shift_id] = record
    next_id += 1
    return jsonify({"id": shift_id, "record": record}), 201


@app.get("/shifts/<int:shift_id>")
def get_shift(shift_id: int):
    if shift_id not in shifts_logs:
        return jsonify({"error": "Shift ID not found"}), 404

    return jsonify({"id": shift_id, "record": shifts_logs[shift_id]}), 200


@app.patch("/shifts/<int:shift_id>")
def update_shift(shift_id: int):
    if shift_id not in shifts_logs:
        return jsonify({"error": "Shift ID not found"}), 404

    try:
        data = get_validated_json_body()
        updates = {
            key: parse_finite_float(key, value)
            for key, value in data.items()
        }
        merged_data = {**shifts_logs[shift_id], **updates}

        record = build_shift_record(
            hours=merged_data["hours"],
            gross_payout=merged_data["gross_payout"],
            fuel_cost=merged_data["fuel_cost"],
            surge_bonus=merged_data.get("surge_bonus", 0.0),
        )
    except InvalidShiftError as e:
        return jsonify({"error": str(e)}), 400

    shifts_logs[shift_id] = record
    return jsonify({"id": shift_id, "record": shifts_logs[shift_id]}), 200

@app.delete("/shifts/<int:shift_id>")
def delete_shift(shift_id: int):
    if shift_id not in shifts_logs:
        return jsonify({"error": "Shift ID not found"}), 404
    del shifts_logs[shift_id]
    return jsonify({"message": "Deleted successfully"}), 200


if __name__ == "__main__":
    app.run(debug=True)

