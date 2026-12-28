from flask import Flask, request, jsonify

class InvalidLoanError(Exception):
    pass

class BookLoan:
    def __init__(self, title:str, days_overdue, fee_per_day=5):
        if not isinstance(title, str) or not title.strip():
            raise InvalidLoanError("Title must not be empty string.")
        if days_overdue < 0 or fee_per_day < 0:
            raise InvalidLoanError("Invalid Entries")
        self.title = title.strip()
        self.days_overdue = days_overdue
        self.fee_per_day = fee_per_day

    def late_fee(self):
        return self.days_overdue * self.fee_per_day
    
    def summary(self):
        return {
            "title": self.title,
            "days_overdue": self.days_overdue,
            "late_fee": round(self.late_fee(), 2)
        }


class StudentLoan(BookLoan):
    def __init__(self, title, days_overdue, fee_per_day, discount_percent: float = 0.0):
        super().__init__(title, days_overdue, fee_per_day)
        if discount_percent <= 0 or discount_percent > 100:
            raise InvalidLoanError("Invalid Entries")
        self.discount_percent = discount_percent


    def late_fee(self):
        return (self.days_overdue * self.fee_per_day) * (1 - self.discount_percent / 100)


app = Flask(__name__)
log = []
    
@app.post("/lender")
def register():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be in JSON format"}), 400
    
    try:
        title = data["title"]
        days_overdue = int(data["days_overdue"])
        fee_per_day = float(data["fee_per_day"])
        discount_percent = float(data.get("discount_percent", 0.0))

        if discount_percent < 0 or discount_percent > 100:
            raise InvalidLoanError("Discount cannot be lesser than 0 and greater than 100.")

        if discount_percent > 0:
            entry = StudentLoan(
                title=title,
                days_overdue=days_overdue,
                fee_per_day=fee_per_day,
                discount_percent=discount_percent
            )
        else:
            entry = BookLoan(
                title=title,
                days_overdue=days_overdue,
                fee_per_day=fee_per_day
            )

    except (KeyError, ValueError, TypeError, InvalidLoanError) as e:
        return jsonify({"error": f"Invalid Entry: {e}"}), 400
    
    record = entry.summary()
    log.append(record)
    return jsonify(record), 201


if __name__ == "__main__":
    app.run(debug=True)
