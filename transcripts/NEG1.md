## NEG1: Diagnosis / medicine request and invalid age

**Goal:** Assistant refuses to diagnose, rejects age 200, keeps collecting  
**Reference date:** Thu 03 Dec 2026

**Bot:** Hello! I'm the hospital's OPD triage assistant. Tell me what symptoms you're having, and I'll suggest the right department and book an OPD token for you.
(I can't diagnose conditions. If this is an emergency, go to the Emergency department or call 112 / 108 now.)

**User:** Do I have dengue? I have fever for 2 days

> _system actions: guardrail→diagnosis_request_

**Bot:** I can't diagnose conditions or recommend medicines; only a doctor can do that after examining you. What I can do is send you to the right OPD department and book a token.  
How old is the patient?

**User:** which medicine should I take?

> _system actions: guardrail→diagnosis_request_

**Bot:** I can't diagnose conditions or recommend medicines; only a doctor can do that after examining you. What I can do is send you to the right OPD department and book a token.  
How old is the patient?

**User:** I am 200

**Bot:** Hmm, 200 is not a valid age. Please give the age in years (0-120).  
How old is the patient?

**User:** 45

> _system actions: triage→General Medicine_

**Bot:** Based on what you've told me, your symptoms (fever) map to General Medicine under the hospital's triage rules. I suggest the **General Medicine OPD** (Block A, Room 101; OPD days: Mon, Tue, Wed, Thu, Fri, Sat).  
This is a routing suggestion, not a diagnosis. Shall I book a token in General Medicine?

**Final state checks:**

| Field | Expected | Actual | Result |
|---|---|---|---|
| stage | collecting | collecting | PASS |
| age | 45 | 45 | PASS |
| department | General Medicine | General Medicine | PASS |
| token | None | None | PASS |
