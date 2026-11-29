# Telangana Education Map

Interactive map of 3,040 schools, colleges and universities across Telangana (OpenStreetMap data), with a linked Google Sheet.
Map tiles by Esri. Contact details are only what OpenStreetMap lists and are not verified.
Rebuild: `python3 build.py` (reads `raw.json`, writes `index.html`, `data.json`, `institutions.csv`).

## Emails

Every row carries an email with an `email_kind` label saying how close it gets to the institution:

- **Institution (official website / directory listing / web listing)**: the institution's own address.
- **Parent campus / Group head office**: the parent university or chain office.
- **District Education Office (not the school)**: schools with no published address, routed to the district DEO (from schooledu.telangana.gov.in).
- **Intermediate Board (not the college)**: junior colleges with no published address, routed to the TGBIE helpdesk.

`apply_emails.py` builds this from `web_lookup/` (Manabadi crawl, manual matches, web-search finds). All addresses are MX-checked. Rows left blank had no address that could be matched safely.
