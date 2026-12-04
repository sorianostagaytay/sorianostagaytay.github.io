# Soriano's Tagaytay Private Villa

Official website of Soriano's Tagaytay Private Villa, Coffee Homes, Patutong Malaki South, Tagaytay City.

Live at https://sorianostagaytay.github.io

- `index.html` is the main website: photos, rooms, rates, booking calendar and price calculator.
- `booked.json` holds the booked nights and is updated automatically from the resort's Google Calendar.
- `availability.html` is the earlier stand-alone availability calendar.

## Booked dates from Google Calendar

`.github/workflows/sync-calendar.yml` runs every 30 minutes. It reads the resort's Google Calendar (sorianostagaytay@gmail.com) through its secret iCal address, saved in this repository as the Actions secret `GCAL_ICS_URL`, and writes only the booked dates to `booked.json`. Event titles and guest details are never published.

Each booked date is one night (check-in 3:00 PM, check-out 12:00 NN the next day). A booking from Dec 4, 3:00 PM to Dec 5, 12:00 NN blocks Dec 4. A same-day item, like an ocular visit, blocks nothing. An all-day event blocks every day it covers. Events marked Free or cancelled are ignored.
