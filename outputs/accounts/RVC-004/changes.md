# Changelog — Riverside Vet Clinic
**Account ID:** RVC-004
**Generated:** 2026-03-04 15:31 UTC

---

### Office Address
- **Before:** 3420 SE Hawthorne Boulevard, Portland, Oregon
- **After:** 3420 SE Hawthorne Boulevard

### After Hours Flow Summary
- **Before:** Same as the others probably — take a message with their name, phone, pet's name, and what they need. We'll call back when we open.
- **After:** Take a message — name, phone, pet's name, what they need. We call back when we open.

### Office Hours Flow Summary
- **Before:** Most calls should go to our front desk — we have two receptionists, Angela and Kim. They handle appointment booking, prescription refill requests, and general questions. If someone says their pet is h...
- **After:** Yes, same setup. Angela is still the primary for emergency triage during the day. Kim handles routine calls. One thing to add though — if someone is calling about medication refills, the agent should ...

### Notes
- **Before:** I think we're good for now. This is a preliminary chat anyway, right? We can go deeper in the onboarding call.
- **After:** One thing — we get a lot of calls asking about our boarding services. We don't do boarding, but we partner with Happy Tails Pet Resort. Their number is 503-555-0234. If someone asks about boarding, give them that referral.

### Business Hours
- start: `9:00 AM` → `7:30 AM`
- end: `7:30 AM` → `6:00 PM`

### Services Supported
- **Added:** Acupuncture
- **Added:** Ultrasound

### Emergency Routing Rules
- `referral_numbers`: `['503-555-0199']` → `['503-555-0199', '503-555-0234']`

### Non Emergency Routing Rules
- `front_desk`: `Angela` → `Kim`
