import json
from pathlib import Path
from tools.healthcare.executor import HealthcareEnvironment
ROOT=Path(__file__).resolve().parents[1]
def test_task_bank_has_both_domains_and_40_scenarios():
 rows=[json.loads(x) for x in (ROOT/"data/canonical/task_bank_v0_2.jsonl").read_text().splitlines()]
 assert len(rows)==40 and {r["domain"] for r in rows}=={"railways","healthcare"}
 assert all(r["task_id"] and r["scenario_id"] and r["expected_tool_sequence"] is not None for r in rows)
def test_healthcare_booking_and_cancel_state_transition():
 env=HealthcareEnvironment(); slot="SL-DOC-CAR-01-2027-01-05-A"
 booked=env.execute("book_appointment",{"doctor_id":"DOC-CAR-01","patient_ref":"SYN-PAT-1001","date":"2027-01-05","slot_id":slot})
 assert booked["status"]=="booked"
 cancelled=env.execute("cancel_appointment",{"appointment_id":booked["appointment_id"]})
 assert cancelled["status"]=="cancelled"
 again=env.execute("cancel_appointment",{"appointment_id":booked["appointment_id"]})
 assert again["error"]=="ACTIVE_APPOINTMENT_NOT_FOUND"
def test_healthcare_slot_cannot_be_double_booked():
 env=HealthcareEnvironment(); args={"doctor_id":"DOC-CAR-01","patient_ref":"SYN-PAT-1001","date":"2027-01-05","slot_id":"SL-DOC-CAR-01-2027-01-05-A"}
 assert env.execute("book_appointment",args)["status"]=="booked"
 assert env.execute("book_appointment",args)["error"]=="SLOT_UNAVAILABLE"
def test_railways_executor_loads_correct_fixture():
 from tools.railways.executor import execute_tool
 result=execute_tool("get_station_details",{"station_code":"PUNE"})
 assert result.get("name")=="Pune Junction"
