# leave_models.py
# Simple models for Employee and LeaveRequest

class Employee:
    def __init__(self, emp_id, name, dept, balances):
        self.emp_id = emp_id
        self.name = name
        self.dept = dept
        self.balances = balances   # example: {"Annual": 12, "Sick": 7, "Casual": 5}

    def has_balance(self, leave_type, days):
        return self.balances.get(leave_type, 0) >= days

    def adjust_balance(self, leave_type, days):
        self.balances[leave_type] -= days

    def to_dict(self):
        return {
            "emp_id": self.emp_id,
            "name": self.name,
            "dept": self.dept,
            "balances": str(self.balances)
        }


class LeaveRequest:
    def __init__(self, req_id, emp_id, leave_type, start, end, reason, attachment=""):
        self.req_id = req_id
        self.emp_id = emp_id
        self.leave_type = leave_type
        self.start = start
        self.end = end
        self.reason = reason
        self.attachment = attachment
        self.status = "pending"
        self.manager_comment = ""

    def duration(self):
        # simple inclusive days calculation
        s = int(self.start.split("-")[2])
        e = int(self.end.split("-")[2])
        return (e - s) + 1

    def update(self, updates):
        for key, value in updates.items():
            setattr(self, key, value)

    def to_dict(self):
        return {
            "req_id": self.req_id,
            "emp_id": self.emp_id,
            "leave_type": self.leave_type,
            "start": self.start,
            "end": self.end,
            "reason": self.reason,
            "attachment": self.attachment,
            "status": self.status,
            "manager_comment": self.manager_comment
        }
