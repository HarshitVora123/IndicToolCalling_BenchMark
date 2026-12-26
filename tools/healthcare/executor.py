"""Deterministic, synthetic healthcare tool environment. No live services."""
import copy, json
from pathlib import Path

class HealthcareEnvironment:
    def __init__(self, db_path=None):
        path = Path(db_path) if db_path else Path(__file__).resolve().parents[2] / "mock_db" / "healthcare.json"
        self.db = json.loads(path.read_text(encoding="utf-8"))
        self.reset()
    def reset(self):
        self.state = copy.deepcopy(self.db)
        self.events = []
    def _event(self, tool, args, result):
        self.events.append({"tool":tool,"arguments":copy.deepcopy(args),"result":copy.deepcopy(result)})
        return result
    def execute(self, tool, arguments):
        a = dict(arguments or {})
        fn = getattr(self, tool, None)
        if fn is None or tool.startswith("_") or not callable(fn): return {"error":"UNKNOWN_TOOL","tool":tool}
        try: return fn(**a)
        except TypeError as e: return {"error":"INVALID_ARGUMENTS","detail":str(e)}
    def search_hospitals(self, city, department=None):
        rows=[h for h in self.state["hospitals"] if h["city"].casefold()==city.casefold() and (not department or department.casefold() in h["departments"])]
        return self._event("search_hospitals",locals_args(city=city,department=department),{"hospitals":rows})
    def get_hospital_details(self, hospital_id):
        h=next((x for x in self.state["hospitals"] if x["hospital_id"]==hospital_id),None)
        return self._event("get_hospital_details",locals_args(hospital_id=hospital_id),h or {"error":"HOSPITAL_NOT_FOUND"})
    def search_doctors(self, specialty, city):
        rows=[d for d in self.state["doctors"] if d["specialty"]==specialty.casefold() and d["city"].casefold()==city.casefold()]
        return self._event("search_doctors",locals_args(specialty=specialty,city=city),{"doctors":rows})
    def get_doctor_details(self, doctor_id):
        d=next((x for x in self.state["doctors"] if x["doctor_id"]==doctor_id),None)
        return self._event("get_doctor_details",locals_args(doctor_id=doctor_id),d or {"error":"DOCTOR_NOT_FOUND"})
    def check_appointment_slots(self, doctor_id, date):
        rows=[s for s in self.state["slots"] if s["doctor_id"]==doctor_id and s["date"]==date and s["status"]=="available"]
        return self._event("check_appointment_slots",locals_args(doctor_id=doctor_id,date=date),{"slots":rows})
    def book_appointment(self, doctor_id, patient_ref, date, slot_id):
        patient=next((p for p in self.state["patients"] if p["patient_ref"]==patient_ref),None)
        slot=next((s for s in self.state["slots"] if s["slot_id"]==slot_id and s["doctor_id"]==doctor_id and s["date"]==date),None)
        if not patient: return self._event("book_appointment",locals_args(doctor_id=doctor_id,patient_ref=patient_ref,date=date,slot_id=slot_id),{"error":"PATIENT_REF_NOT_FOUND"})
        if not slot or slot["status"]!="available": return self._event("book_appointment",locals_args(doctor_id=doctor_id,patient_ref=patient_ref,date=date,slot_id=slot_id),{"error":"SLOT_UNAVAILABLE"})
        slot["status"]="booked"; appt={"appointment_id":f"APT-{len(self.state['appointments'])+1:04d}","doctor_id":doctor_id,"patient_ref":patient_ref,"date":date,"slot_id":slot_id,"status":"booked"}; self.state["appointments"].append(appt)
        return self._event("book_appointment",locals_args(doctor_id=doctor_id,patient_ref=patient_ref,date=date,slot_id=slot_id),appt)
    def get_appointment(self, appointment_id):
        x=next((a for a in self.state["appointments"] if a["appointment_id"]==appointment_id),None)
        return self._event("get_appointment",locals_args(appointment_id=appointment_id),x or {"error":"APPOINTMENT_NOT_FOUND"})
    def cancel_appointment(self, appointment_id):
        x=next((a for a in self.state["appointments"] if a["appointment_id"]==appointment_id),None)
        if not x or x["status"]!="booked": return self._event("cancel_appointment",locals_args(appointment_id=appointment_id),{"error":"ACTIVE_APPOINTMENT_NOT_FOUND"})
        x["status"]="cancelled"
        slot=next((s for s in self.state["slots"] if s["slot_id"]==x["slot_id"]),None)
        if slot: slot["status"]="available"
        return self._event("cancel_appointment",locals_args(appointment_id=appointment_id),x)
    def reschedule_appointment(self, appointment_id, new_slot_id):
        x=next((a for a in self.state["appointments"] if a["appointment_id"]==appointment_id and a["status"]=="booked"),None)
        new=next((s for s in self.state["slots"] if s["slot_id"]==new_slot_id and s["status"]=="available"),None)
        if not x or not new: return self._event("reschedule_appointment",locals_args(appointment_id=appointment_id,new_slot_id=new_slot_id),{"error":"APPOINTMENT_OR_SLOT_UNAVAILABLE"})
        old=next((s for s in self.state["slots"] if s["slot_id"]==x["slot_id"]),None)
        if old: old["status"]="available"
        new["status"]="booked"; x["slot_id"]=new_slot_id; x["date"]=new["date"]
        return self._event("reschedule_appointment",locals_args(appointment_id=appointment_id,new_slot_id=new_slot_id),x)

def locals_args(**kwargs): return kwargs
