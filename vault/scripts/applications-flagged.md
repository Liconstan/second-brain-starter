---
type: state
updated: [SYNC_START_DATE]
source: skills/agent/application-rolling-review
---

# Applicants already rated

One line per applicant: date rated | name | record id | rating | reason. The skill `application-rolling-review` reads this file first and rates only the applicants that are not listed here; the daily review flags the new Strong ones. Ratings: Strong, Maybe, Not now. Newest at the end. When the applications move to a new table, write one line that says so, with the date, above the first record of the new table.

{YYYY-MM-DD | Name | record id | Strong, Maybe or Not now | one clause: the reason}
