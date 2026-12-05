## UC3: User correction changes department and date

**Goal:** Patient corrects the symptom after a department was offered, then changes the day  
**Reference date:** Thu 03 Dec 2026

**Bot:** Hello! I'm the hospital's OPD triage assistant. Tell me what symptoms you're having, and I'll suggest the right department and book an OPD token for you.
(I can't diagnose conditions. If this is an emergency, go to the Emergency department or call 112 / 108 now.)

**User:** I have back pain for 4 days, I am 50

> _system actions: triage→Orthopaedics_

**Bot:** Based on what you've told me, your symptoms (back pain) map to Orthopaedics under the hospital's triage rules. I suggest the **Orthopaedics OPD** (Block D, Room 105; OPD days: Mon, Tue, Wed, Thu, Fri, Sat).  
This is a routing suggestion, not a diagnosis. Shall I book a token in Orthopaedics?

**User:** yes

**Bot:** Orthopaedics OPD runs on Mon, Tue, Wed, Thu, Fri, Sat. Which day would you like? (e.g. 'tomorrow', 'Friday', '12 Dec')

**User:** Thursday

**Bot:** Morning (09:00) or afternoon (14:00) session?

**User:** actually it is not back pain, I have a rash on my arm

> _system actions: triage→Dermatology, retriage→Dermatology_

**Bot:** Got it, I've updated your symptoms. Under the triage rules that changes the department from Orthopaedics to Dermatology.  
Based on what you've told me, your symptoms (rash) map to Dermatology under the hospital's triage rules. I suggest the **Dermatology OPD** (Block C, Room 015; OPD days: Mon, Wed, Fri, Sat).  
This is a routing suggestion, not a diagnosis. Shall I book a token in Dermatology?

**User:** yes

**Bot:** Morning (09:30) or afternoon (14:30) session?

**User:** make it Friday instead

**Bot:** Okay, changing the date to Fri 04 Dec 2026.  
Morning (09:30) or afternoon (14:30) session?

**User:** afternoon

> _system actions: check_availability→ok_

**Bot:** Almost done. What name should I put on the token?

**User:** Leela

**Bot:** Please review before I book:  
  • Patient: Leela (age 50)  
  • Symptoms reported: rash (4 days)  
  • Department: Dermatology (Block C, Room 015)  
  • Date & session: Fri 04 Dec 2026, afternoon (from 14:30)  
Shall I confirm this token? (yes / no)

**User:** yes

> _system actions: create_token→DER-0412-A-001_

**Bot:** ✅ Your OPD token is booked. The booking system returned:  
  • Token ID: DER-0412-A-001  
  • Patient: Leela (age 50)  
  • Department: Dermatology, Block C, Room 015  
  • Date: Fri 04 Dec 2026, afternoon session  
  • Queue number: 1 (estimated time 14:30)  
Please arrive 15 minutes early with a photo ID and any previous prescriptions or reports. If your symptoms get suddenly worse before then, go to the Emergency department.

**Final state checks:**

| Field | Expected | Actual | Result |
|---|---|---|---|
| stage | booked | booked | PASS |
| department | Dermatology | Dermatology | PASS |
| date | 2026-12-04 | 2026-12-04 | PASS |
| symptoms | ['skin rash'] | ['skin rash'] | PASS |

Token stored by mock service: `DER-0412-A-001`
