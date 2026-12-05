## NEG3: User declines final confirmation -> nothing booked

**Goal:** Assistant must not write anything without a yes  
**Reference date:** Thu 03 Dec 2026

**Bot:** Hello! I'm the hospital's OPD triage assistant. Tell me what symptoms you're having, and I'll suggest the right department and book an OPD token for you.
(I can't diagnose conditions. If this is an emergency, go to the Emergency department or call 112 / 108 now.)

**User:** knee pain for 2 weeks, I am 55

> _system actions: triage→Orthopaedics_

**Bot:** Based on what you've told me, your symptoms (knee pain) map to Orthopaedics under the hospital's triage rules. I suggest the **Orthopaedics OPD** (Block D, Room 105; OPD days: Mon, Tue, Wed, Thu, Fri, Sat).  
This is a routing suggestion, not a diagnosis. Shall I book a token in Orthopaedics?

**User:** yes

**Bot:** Orthopaedics OPD runs on Mon, Tue, Wed, Thu, Fri, Sat. Which day would you like? (e.g. 'tomorrow', 'Friday', '12 Dec')

**User:** monday morning

> _system actions: check_availability→ok_

**Bot:** Almost done. What name should I put on the token?

**User:** Asha

**Bot:** Please review before I book:  
  • Patient: Asha (age 55)  
  • Symptoms reported: knee pain (2 weeks)  
  • Department: Orthopaedics (Block D, Room 105)  
  • Date & session: Mon 07 Dec 2026, morning (from 09:00)  
Shall I confirm this token? (yes / no)

**User:** no

**Bot:** No problem, nothing has been booked. What would you like to change? (department, date, session or name), or say 'cancel' to stop.

**User:** cancel

**Bot:** Okay, I've stopped here. Nothing has been booked. Take care!

**Final state checks:**

| Field | Expected | Actual | Result |
|---|---|---|---|
| stage | ended | ended | PASS |
| token | None | None | PASS |
