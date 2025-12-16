# leave_main.py
# Simple CLI to use the system

from leave_manager import LeaveManager
from leave_models import LeaveRequest

lm = LeaveManager("employees.csv", "requests.csv", "leave_actions.log")

while True:
    print("\n===== Leave Management System =====")
    print("1. Employee Menu")
    print("2. Manager Menu")
    print("3. Exit")
    ch = input("Enter choice: ")

    # ---------------- EMPLOYEE MENU ---------------- #
    if ch == "1":
        emp_id = input("Enter Employee ID: ")

        print("\n1. Apply for Leave")
        print("2. Edit Request")
        print("3. Cancel Request")
        print("4. View Balances")
        print("5. View My Requests")
        emp_ch = input("Enter choice: ")

        if emp_ch == "1":
            req_id = input("Enter Request ID: ")
            ltype = input("Leave type (Annual/Sick/Casual/Unpaid): ")
            start = input("Start date (YYYY-MM-DD): ")
            end = input("End date (YYYY-MM-DD): ")
            reason = input("Reason: ")

            req = LeaveRequest(req_id, emp_id, ltype, start, end, reason)
            ok, msg = lm.create_request(req)
            print(msg)

        elif emp_ch == "2":
            r = input("Enter Request ID to edit: ")
            field = input("Field to edit (start/end/reason): ")
            value = input("New value: ")
            ok, msg = lm.edit_request(r, {field: value})
            print(msg)

        elif emp_ch == "3":
            r = input("Enter Request ID to cancel: ")
            ok, msg = lm.cancel_request(r)
            print(msg)

        elif emp_ch == "4":
            emp = lm.employees.get(emp_id)
            print(emp.balances)

        elif emp_ch == "5":
            lm.show_requests(lambda r: r.emp_id == emp_id)

    # ---------------- MANAGER MENU ---------------- #
    elif ch == "2":
        mgr = input("Enter Manager ID: ")

        print("\n1. View Pending Requests")
        print("2. Approve Request")
        print("3. Reject Request")
        print("4. Export History")

        m = input("Enter choice: ")

        if m == "1":
            lm.show_requests(lambda r: r.status == "pending")

        elif m == "2":
            r = input("Enter Request ID: ")
            c = input("Manager Comment: ")
            ok, msg = lm.approve_request(r, mgr, c)
            print(msg)

        elif m == "3":
            r = input("Enter Request ID: ")
            c = input("Manager Comment: ")
            ok, msg = lm.reject_request(r, mgr, c)
            print(msg)

        elif m == "4":
            fn = input("File name to export (ex: history.csv): ")
            lm.export_history(fn)
            print("Exported.")

    elif ch == "3":
        print("Exiting...")
        break
