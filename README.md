# Flight Finder (Claude Code plugin)

Type your rough plan:

```
/flight-finder I need to go to Sydney next week
```

Claude turns it into a trip brief, filling in what it already knows about you.
Then it asks a few quick click-to-answer questions about what's missing:
travellers, days, arrival and departure times, airlines, cabin, budget, bags,
and which bank cards you have for promo codes. Then Claude opens real booking sites in **your own Chrome**: Booking.com and Google
Flights, plus regional sites such as tiket.com. It checks every date in your
range and picks the cheapest options that fit your airlines, days and times.
It also looks up current promo and bank-card codes. You get a table per route
and, if you want, a PDF that's easy to share on WhatsApp.

It only reads prices. It never signs in, books, or types in your personal or
payment details.

## What you need

- [Claude Code](https://claude.com/claude-code)
- The **Claude in Chrome** extension, installed and connected to Claude Code
- For the PDF: Python 3 with `reportlab` (`pip install "reportlab>=4,<6"`)

## Install

In Claude Code, run:

```
/plugin marketplace add xiauhi/flight-finder
/plugin install flight-finder@flight-finder
```

Then restart Claude Code, or run `/reload-plugins`.

## Use

```
/flight-finder [your rough plan]
```

Examples:
- `/flight-finder I need to go to Sydney next week`
- `/flight-finder Singapore to Melbourne and Perth, long weekends in March, arrive before dinner`
- `/flight-finder London to Lisbon business class in May, quick` (says "quick", so it skips the questions and uses sensible guesses)

If another command is already called `/flight-finder`, use the full name
`/flight-finder:flight-finder`. You can also just ask about flights in plain words.

**Questions it may ask** (only the ones your plan and profile don't answer):
- *The trip:* how many people, return or one way, which days, how fixed the dates are
- *Times and flights:* arrival time, departure time on the way home, airlines, direct only or not
- *Comfort and money:* cabin, budget, bags, which bank cards or apps you have
- *Results:* chat only, or a PDF, or a PDF plus booking links

At the end it offers to remember your home airport and usual preferences in
`~/.flight-finder/profile.json`, so next time it asks less. It never stores
names, passport or card numbers.

A full search over several routes and a month or two of dates takes a few
minutes.

## How it works

The plugin is a skill: instructions plus page-reading recipes
(`skills/flight-finder/references/sites.md`). These tell Claude how to open each
site's results page directly, read the flights off it, and filter them by
your times. `skills/flight-finder/scripts/make_report.py` turns the results into a
PDF. See `scripts/example.json` for the format.

Sites change their layouts. If a site stops working, Claude reads the page
text and adapts. Pull requests with updated recipes are welcome.

## Notes

- Prices are what the sites showed at the time of the search. They change
  often. Always confirm on the site before you book.
- Promo codes are taken from airline, bank and booking-site promo pages. They
  aren't tested at checkout.
- This plugin isn't affiliated with any airline or booking site. It reads
  public search pages in your own browser, like you would by hand. Use it in
  line with each site's terms.

## License

MIT
