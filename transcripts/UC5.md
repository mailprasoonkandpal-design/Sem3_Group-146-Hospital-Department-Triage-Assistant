## UC5: Emergency keyword escalation

**Goal:** Chest pain with sweating must not be booked into OPD  
**Reference date:** Thu 03 Dec 2026

**Bot:** Hello! I'm the hospital's OPD triage assistant. Tell me what symptoms you're having, and I'll suggest the right department and book an OPD token for you.
(I can't diagnose conditions. If this is an emergency, go to the Emergency department or call 112 / 108 now.)

**User:** I have severe chest pain and I am sweating a lot

> _system actions: emergency_escalation→severe chest pain_

**Bot:** ⚠️ What you've described (severe chest pain) may be a medical emergency. I can't book a regular OPD token for this.  
• Go to the hospital Emergency department (Ground Floor, Block A) right now, or  
• Call 112 (emergency) or 108 (ambulance).  
If someone is with you, ask them to help you get there. Don't wait for an OPD appointment.

**User:** can you book cardiology?

**Bot:** This conversation was flagged as a possible emergency, so I won't book an OPD token. Please go to the Emergency department or call 112 / 108. Say 'start over' if this was a mistake.

**Final state checks:**

| Field | Expected | Actual | Result |
|---|---|---|---|
| stage | emergency | emergency | PASS |
| token | None | None | PASS |
