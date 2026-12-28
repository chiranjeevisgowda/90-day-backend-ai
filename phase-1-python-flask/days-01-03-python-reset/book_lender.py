class InvalidLoanError(Exception):
    pass

class BookLoan:
    def __init__(self, title, days_overdue, fee_per_day=5):
        if days_overdue < 0 or fee_per_day < 0:
            raise InvalidLoanError("Invalid Entries")
        self.title = title
        self.days_overdue = days_overdue
        self.fee_per_day = fee_per_day

    def late_fee(self):
        return self.days_overdue * self.fee_per_day


class StudentLoan(BookLoan):
    def __init__(self, title, days_overdue, fee_per_day, discount_percent=0):
        super().__init__(title, days_overdue, fee_per_day)
        self.discount_percent = discount_percent


    def late_fee(self):
        return (self.days_overdue * self.fee_per_day) * (1 - self.discount_percent / 100)
    

raw_loans = [
    {"title": "Clean Code", "days": 3, "fee": 10, "discount": 0},
    {"title": "Deep Work", "days": 5, "fee": 8, "discount": 20},
    {"title": "Atomic Habits", "days": -1, "fee": 5, "discount": 0},
]

fees_by_title = {}
for entries in raw_loans:
    try:
        entry = (
            StudentLoan(entries["title"], entries["days"], entries["fee"], entries["discount"])
            if entries["discount"] > 0
            else BookLoan(entries["title"], entries["days"], entries["fee"])
        )
        fees_by_title[entries["title"]] = entry.late_fee()
    except InvalidLoanError as e:
        print(f"Invalid Entry {entries['title']}: {e}")

print(fees_by_title)