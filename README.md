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
- **Affiliating university (not the college)**: colleges with no published address, routed to the registrar of the affiliating university (JNTUH for engineering/pharmacy, Kaloji for medical, else the district's state university).
- **Technical Education Board (not the college)**: polytechnics, routed to SBTET.
- **District Education Office (no institution email found)**: coaching centres and unidentifiable entries, routed to the district DEO.

`apply_emails.py` builds this from `web_lookup/` (Manabadi crawl, manual matches, web-search finds). All addresses are MX-checked. Every row has an email; filter on the email type to separate direct addresses from forwarding offices.

## Scope

`study.py` keeps study-related institutions only (schools, kindergartens, colleges, universities, research institutes, academic coaching and tuition, language schools). It drops driving schools, music/dance/art/film/culinary classes, sports grounds, hostels, hospitals, staff-training academies and non-institution map points. `data_all.json` keeps the unfiltered list that `apply_emails.py` indexes into.
