class InvalidShiftError(Exception):
    pass

class ShiftEntry:
    def __init__(self, hours: float, gross_payout: float, fuel_cost: float = 0.0) -> None:
        if hours <= 0 or gross_payout < 0 or fuel_cost < 0:
            raise InvalidShiftError("Hours mus be > 0; payout and fuel must be > 0.")
        self.hours = hours
        self.gross_payout = gross_payout
        self.fuel_cost = fuel_cost

    def net_hourly_rate(self) -> float:
        return (self.gross_payout - self.fuel_cost) / self.hours
        
    def summary(self) -> dict:
        return {"Net_hourly_rate" : round(self.net_hourly_rate(), 2), "Hours" : self.hours}
        
class PeakShiftEntry(ShiftEntry):
    def __init__(self, hours, gross_payout, fuel_cost = 0, surge_bonus: float = 0.0) -> None:
        super().__init__(hours, gross_payout, fuel_cost)
        if surge_bonus < 0:
            raise InvalidShiftError("Surge bonus cannot be negative.")
        self.surge_bonus = surge_bonus
        
    def net_hourly_rate(self) -> float:
        return (self.gross_payout + self.surge_bonus - self.fuel_cost) / self.hours

raw_shifts = [
    {"id": "s1", "hours": 4.0, "gross": 600.0, "fuel": 80.0, "surge":0.0},
    {"id": "s2", "hours": 5.0, "gross": 700.0, "fuel": 90.0, "surge": 120.0},
    {"id": "s3", "hours": 3.0, "gross": 250.0, "fuel": 70.0, "surge": 0.0},
]
try:
    bad_shift = ShiftEntry(hours=0, gross_payout=500, fuel_cost=50)
except InvalidShiftError as e:
    print(f"Caught expected error: {e}")


entries = [
    PeakShiftEntry(s["hours"], s["gross"], s["fuel"], s["surge"]) if s["surge"] else ShiftEntry(s["hours"], s["gross"], s["fuel"])
    for s in raw_shifts
]

rates_by_id = {}
for s in raw_shifts:
    try:
        entry = (
            PeakShiftEntry(s["hours"], s["gross"], s["fuel"], s["surge"])
            if s["surge"] > 0
            else ShiftEntry(s["hours"], s["gross"], s["fuel"])
        )
        rates_by_id[s["id"]] = round(entry.net_hourly_rate(), 2)
    except InvalidShiftError as e:
        print(f"Skipping invalid shift {s['id']}: {e}")

low_efficiency = [shift_id for shift_id, rate in rates_by_id.items() if rate < 130.0]

print("Rates:", rates_by_id)
print("Low efficiency:", low_efficiency)