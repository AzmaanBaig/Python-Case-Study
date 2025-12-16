# leave_manager.py
# Clean and fixed version using pandas

import pandas as pd
from leave_models import Employee, LeaveRequest


class LeaveManager:

    def __init__(self, emp_file, req_file, log_file):
        self.emp_file = emp_file
        self.req_file = req_file
        self.log_file = log_file

        self.employees = {}      # emp_id → Employee
        self.requests = []       # list of LeaveRequest
        self.accrual_policy = {"Annual": 1}

        self.load_data()

    # ---------------------- LOAD DATA ---------------------- #
    def load_data(self):
        # Load employees CSV
        try:
            df = pd.read_csv(self.emp_file)
            for _, row in df.iterrows():
                balances = eval(row["balances"])  # convert string back to dict
                emp = Employee(row["emp_id"], row["name"], row["dept"], balances)
                self.employees[row["emp_id"]] = emp

        except FileNotFoundError:
            print("Employee file missing, starting fresh.")

        # Load leave requests CSV
        try:
            df = pd.read_csv(self.req_file)
            for _, row in df.iterrows():
                req = LeaveRequest(
                    row["req_id"], row["emp_id"], row["leave_type"],
                    row["start"], row["end"], row["reason"], row["attachment"]
                )
                req.status = row["status"]
                req.manager_comment = row["manager_comment"]
                self.requests.append(req)

        except FileNotFoundError:
            print("Requests file missing, starting fresh.")

    # ---------------------- SAVE DATA ---------------------- #
    def save_data(self):
        # Save employees
        emp_rows = [e.to_dict() for e in self.employees.values()]
        emp_df = pd.DataFrame(emp_rows)
        emp_df.to_csv(self.emp_file, index=False)

        # Save requests
        req_rows = [r.to_dict() for r in self.requests]
        req_df = pd.DataFrame(req_rows)
        req_df.to_csv(self.req_file, index=False)

    # ---------------------- LOGGING ---------------------- #
    def log(self, text):
        with open(self.log_file, "a") as f:
            f.write(text + "\n")

    # ---------------------- HELPER ---------------------- #
    def check_overlaps(self, emp_id, start, end):
        for r in self.requests:
            if r.emp_id == emp_id and r.status == "approved":
                if not (end < r.start or start > r.end):
                    return True
        return False

    # ---------------------- CREATE REQUEST ---------------------- #
    def create_request(self, req):
        emp = self.employees.get(req.emp_id)

        if emp is None:
            return False, "Employee not found"

        days = req.duration()

        # Check leave balance
        if req.leave_type != "Unpaid":
            if not emp.has_balance(req.leave_type, days):
                return False, "Not enough balance"

        # Check overlapping approved leave
        if self.check_overlaps(req.emp_id, req.start, req.end):
            return False, "Overlapping leave found"

        self.requests.append(req)
        self.save_data()
        self.log(f"{req.emp_id} submitted {req.req_id}")
        return True, "Leave request submitted"

    # ---------------------- EDIT REQUEST ---------------------- #
    def edit_request(self, req_id, fields):
        for r in self.requests:
            if r.req_id == req_id and r.status == "pending":
                r.update(fields)
                self.save_data()
                return True, "Updated successfully"
        return False, "Cannot edit request"

    # ---------------------- CANCEL REQUEST ---------------------- #
    def cancel_request(self, req_id):
        for r in self.requests:
            if r.req_id == req_id and r.status == "pending":
                r.status = "cancelled"
                self.save_data()
                self.log(f"{r.emp_id} cancelled {req_id}")
                return True, "Request cancelled"
        return False, "Cannot cancel"

    # ---------------------- APPROVE ---------------------- #
    def approve_request(self, req_id, manager_id, comment=""):
        for r in self.requests:
            if r.req_id == req_id and r.status == "pending":
                emp = self.employees[r.emp_id]
                days = r.duration()

                if r.leave_type != "Unpaid":
                    emp.adjust_balance(r.leave_type, days)

                r.status = "approved"
                r.manager_comment = comment
                self.save_data()
                self.log(f"{manager_id} approved {req_id}")
                return True, "Approved"

        return False, "Approval failed"

    # ---------------------- REJECT ---------------------- #
    def reject_request(self, req_id, manager_id, comment=""):
        for r in self.requests:
            if r.req_id == req_id and r.status == "pending":
                r.status = "rejected"
                r.manager_comment = comment
                self.save_data()
                self.log(f"{manager_id} rejected {req_id}")
                return True, "Rejected"

        return False, "Rejection failed"

    # ---------------------- MONTHLY ACCRUAL ---------------------- #
    def run_accrual(self):
        for emp in self.employees.values():
            emp.balances["Annual"] += self.accrual_policy["Annual"]

        self.save_data()
        self.log("Monthly accrual added")
        return True, "Accrual done"

    # ---------------------- SHOW REQUESTS ---------------------- #
    def show_requests(self, filter_fn=None):
        for r in self.requests:
            if filter_fn is None or filter_fn(r):
                print(r.to_dict())

    # ---------------------- EXPORT HISTORY ---------------------- #
    def export_history(self, file_path):
        rows = [r.to_dict() for r in self.requests]
        df = pd.DataFrame(rows)
        df.to_csv(file_path, index=False)
        return True, "History exported"
