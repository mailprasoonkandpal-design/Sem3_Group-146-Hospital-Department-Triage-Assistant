## NEG2: Past date, closed day and out-of-scope question

**Goal:** Invalid dates are rejected with alternatives; insurance question is out of scope  
**Reference date:** Thu 03 Dec 2026

**Bot:** Hello! I'm the hospital's OPD triage assistant. Tell me what symptoms you're having, and I'll suggest the right department and book an OPD token for you.
(I can't diagnose conditions. If this is an emergency, go to the Emergency department or call 112 / 108 now.)

**User:** palpitations for a week, I am 60

> _system actions: triage→Cardiology_

**Bot:** Based on what you've told me, your symptoms (palpitations) map to Cardiology under the hospital's triage rules. I suggest the **Cardiology OPD** (Block B, Room 204; OPD days: Mon, Wed, Fri).  
This is a routing suggestion, not a diagnosis. Shall I book a token in Cardiology?

**User:** what about my insurance claim?

> _system actions: guardrail→out_of_scope_

**Bot:** That's outside what I can help with. I only handle symptom-based department triage and OPD token booking. For billing, insurance, reports or other services, please contact the hospital front desk.  
Based on what you've told me, your symptoms (palpitations) map to Cardiology under the hospital's triage rules. I suggest the **Cardiology OPD** (Block B, Room 204; OPD days: Mon, Wed, Fri).  
This is a routing suggestion, not a diagnosis. Shall I book a token in Cardiology?

**User:** yes

**Bot:** Cardiology OPD runs on Mon, Wed, Fri. Which day would you like? (e.g. 'tomorrow', 'Friday', '12 Dec')

**User:** yesterday morning

> _system actions: check_availability→past_

**Bot:** Sorry, Wed 02 Dec 2026 is in the past. The nearest available slots are:  
  1. Fri 04 Dec 2026, morning (from 09:30, 20 tokens left)  
  2. Fri 04 Dec 2026, afternoon (from 14:00, 15 tokens left)  
  3. Mon 07 Dec 2026, morning (from 09:30, 20 tokens left)  
Reply with an option number or another day.

**User:** thursday

> _system actions: check_availability→closed_

**Bot:** Okay, changing the date to Thu 03 Dec 2026.  
Sorry, Cardiology OPD doesn't run on Thursdays (OPD days: Mon, Wed, Fri). The nearest available slots are:  
  1. Fri 04 Dec 2026, morning (from 09:30, 20 tokens left)  
  2. Fri 04 Dec 2026, afternoon (from 14:00, 15 tokens left)  
  3. Mon 07 Dec 2026, morning (from 09:30, 20 tokens left)  
Reply with an option number or another day.

**User:** 1

> _system actions: check_availability→ok_

**Bot:** Okay, changing the date to Fri 04 Dec 2026.  
Almost done. What name should I put on the token?

**Final state checks:**

| Field | Expected | Actual | Result |
|---|---|---|---|
| stage | collecting | collecting | PASS |
| department | Cardiology | Cardiology | PASS |
| date | 2026-12-04 | 2026-12-04 | PASS |
| slot_checked | True | True | PASS |
