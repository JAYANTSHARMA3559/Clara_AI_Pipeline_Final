# Changelog — Green Valley Plumbing
**Account ID:** GVP-001
**Generated:** 2026-03-04 15:31 UTC

---

### Office Address
- **Before:** 4210 South Lamar Boulevard, Suite 108, Austin, Texas
- **After:** 4210 South Lamar Boulevard, Suite 108, Austin TX

### After Hours Flow Summary
- **Before:** Most of those should go to our front desk. Sarah handles scheduling and she's pretty much available all day during office hours. If she doesn't answer, take a message and we'll call back. Just take a message. Name, number, what they need, and let them know we'll reach out first thing in the morning.
- **After:** Yes. Name, phone, issue. We call back next business day. But also ask them their preferred callback time if possible.

### Office Hours Flow Summary
- **Before:** Most of those should go to our front desk. Sarah handles scheduling and she's pretty much available all day during office hours. If she doesn't answer, take a message and we'll call back.
- **After:** Yes, Sarah's still at the front desk. But we hired a second person, Amanda, who helps with overflow. So if Sarah doesn't answer after 30 seconds, try Amanda.

### Notes
- **Before:** *(not set)*
- **After:** Yeah, same address — 4210 South Lamar Boulevard, Suite 108, Austin TX. Oh, and mention that parking is available in the back of the building. People always ask. | One thing — for the greeting, I want it to sound friendly but professional. Something like "Thank you for calling Green Valley Plumbing, how can I help you today?" Not robotic.

### Business Hours
- timezone: `unknown` → `US/Central`

### Emergency Definition
- **Added:** Hot Water Heater Failure
- **Added:** No Hot Water

### Emergency Routing Rules
- **Added** `transfer_timeout_seconds`: 30

### Non Emergency Routing Rules
- `front_desk`: `Scheduling` → `Still`
- `scheduling`: `Sarah` → `Still`

### Call Transfer Rules
- `timeout_seconds`: `45` → `60`

### Questions / Unknowns
- **Resolved:** business_hours.timezone could not be determined from the transcript
