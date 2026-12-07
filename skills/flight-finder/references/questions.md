# Trip brief: sections and questions

These are all the details a search can use. Fill each one from, in this order:
1. what the user typed after the command;
2. the saved profile (`~/.flight-finder/profile.json`), if there is one;
3. travel facts you already know about the person (home city or airport,
   usual airlines, currency), the computer's timezone and locale. Don't copy
   other personal details into the brief or the PDF;
4. a sensible default.

Mark each detail as **given** (they said it), **known** (from the profile or
your context), **guess** (a default you picked) or **missing**.

Ask only about **missing** details and **guesses** that change the price a lot.
Keep the trivial guesses, and list them in the brief so the user can correct
them.

Use AskUserQuestion. It takes at most 4 questions per call and 2-4 options per
question, and it adds an "Other" box automatically. Put your best guess first
and mark it "(Recommended)" or "(from your profile)". Skip any round where
nothing needs asking.

---

## Round 0: Where and when (plain text, only if missing)

Routes and dates don't fit buttons. If the user gave no destination or no
time, ask once in chat:

> Where are you flying from and to, and roughly when?

Work out the airport codes yourself. If a city has several airports (e.g.
Jakarta CGK/HLP, Bangkok BKK/DMK, London), search the main one for the airlines
asked for, and mention the others. If the origin is missing, use the profile's
home airport, or the city the user lives in if you know it.

Turn relative dates ("next week", "after Eid", "school holidays") into real
dates using today's date. Say which dates you picked.

## Round 1: The trip

| # | Question | Options |
|---|---|---|
| 1 | How many people? | Just me · 2 adults · Family with kids (then ask the children's ages: infant under 2, child 2-11) |
| 2 | What kind of trip? | Return · One way · Different cities in and out |
| 3 | Which days? | Weekend (Fri out, Sun back) · Long weekend (Thu/Fri to Sun/Mon) · Set length (e.g. 5 nights) · Any days, cheapest wins |
| 4 | How fixed are your dates? | Exact dates · Within the range I gave · Flexible, show me the cheapest time |

## Round 2: Times and flights

| # | Question | Options |
|---|---|---|
| 5 | What time do you want to arrive? | Morning (6-10am) · Midday (10am-2pm) · Afternoon/evening · Don't mind |
| 6 | What time do you want to leave on the way home? | Morning · Midday · Afternoon/evening · Don't mind |
| 7 | Which airlines? | Full-service only · Any airline, budget too · Only these (type) · Avoid these (type) |
| 8 | Direct flights only? | Direct only · 1 stop is fine if cheaper · Don't mind |

## Round 3: Comfort and money

| # | Question | Options |
|---|---|---|
| 9 | Cabin class? | Economy · Premium economy · Business · Different per route (type) |
| 10 | Budget per person? | Cheapest, whatever it is · Under an amount (type) · Show me options in each price range |
| 11 | Bags? | Cabin bag only · 1 checked bag · 2+ checked bags |
| 12 | Which cards or apps do you have? (multi-select, used for promo codes) | Bank card (type the bank) · Booking app (tiket.com, Traveloka...) · Frequent-flyer member · Skip |

For budget airlines, add the cost of the bags to the price.

## Round 4: The result

| # | Question | Options |
|---|---|---|
| 13 | How do you want the results? | Summary in chat · Chat + PDF to share · Chat + PDF + booking links |

Often fold this into round 3, since round 3 can have 4 questions.

---

## Quick mode

If the user says "just search", "quick", or "use defaults", skip the rounds.
Show the brief with your guesses and start searching.

## Brief format

Show this before the first round. Update it after each round. Show it one last
time before searching:

```
Trip brief
  Route        SIN -> SYD, return                     (known: you live in Singapore)
  Dates        Mon 8 Mar - Sun 14 Mar 2027            (given: "next week")
  Travellers   1 adult                                (guess)
  Days         any                                    (missing)
  Arrive       -                                      (missing)
  Leave home   -                                      (missing)
  Airlines     SQ, Qantas, Scoot                      (known: profile)
  Stops        direct only                            (guess)
  Cabin        economy                                (guess)
  Budget       -                                      (missing)
  Bags         1 checked                              (guess)
  Promo cards  -                                      (missing)
  Sites        Booking.com, Google Flights            (no regional site needed)
  Currency     SGD                                    (known)
```

Then a final one-line summary before searching:

> Searching SIN-SYD return, 1 adult, 8-14 Mar, arrive before 8pm, leave 10-2,
> SQ/Qantas/Scoot, direct, economy, 1 checked bag. About 3-5 minutes.
