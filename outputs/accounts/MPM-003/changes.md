# Changelog — Metro Property Mgmt
**Account ID:** MPM-003
**Generated:** 2026-03-04 15:31 UTC

---

### Office Address
- **Before:** 1100 Champa Street, Suite 450, Denver, Colorado
- **After:** 1100 Champa Street, Suite 450

### After Hours Flow Summary
- **Before:** We have a maintenance coordinator, Jorge, who's on call after hours. The AI should get the tenant's name, unit number, phone number, and a description of the issue, then try to reach Jorge. If he doesn't answer, let the tenant know we received the request and someone will reach out within the hour. Take a message. Tenant name, unit number, what they need. We'll handle it the next business day.
- **After:** Forty-five seconds, then take a message.

### Office Hours Flow Summary
- **Before:** For maintenance issues, route to our maintenance line. For lease or payment questions, those go to our admin team — usually Rachel handles those. General inquiries can go to reception.
- **After:** Route calls to the front desk during business hours.

### Notes
- **Before:** *(not set)*
- **After:** Yeah — for the greeting, I want it to say "Thank you for calling Metro Property Management. Are you calling about an existing maintenance issue, a leasing inquiry, or something else?" That way we can route faster.

### Emergency Definition
- **Added:** Broken Lock
- **Added:** Security Issue

### Emergency Routing Rules
- **Added** `referral_numbers`: ['720-555-0342']

### Non Emergency Routing Rules
- **Added** `note`: no routing rules extracted

### Questions / Unknowns
- **New:** services_supported not found
