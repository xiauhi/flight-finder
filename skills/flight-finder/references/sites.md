# Site recipes

Each recipe gives a URL you can open directly (no clicking through forms) and
a script that reads the results off the page. Swap in the values: IATA codes,
dates as `YYYY-MM-DD`, and the time windows in hours (e.g. `10` and `14`).

Sites change their layouts. If a script returns nothing, call `get_page_text`,
look at how the page text is laid out, and adjust the script.

---

## Booking.com flights (worldwide, return fares)

```
https://flights.booking.com/flights/SIN.AIRPORT-SYD.AIRPORT/?type=ROUNDTRIP&adults=1&cabinClass=ECONOMY&from=SIN.AIRPORT&to=SYD.AIRPORT&depart=2027-03-18&return=2027-03-22&sort=CHEAPEST&stops=0&airlines=SQ%2CQF%2CTR&lang=en-us&currency=SGD
```

- `cabinClass`: `ECONOMY`, `PREMIUM_ECONOMY`, `BUSINESS` or `FIRST`.
- `airlines`: comma-separated (`%2C`) IATA airline codes. Leave it out for all
  airlines. Some codes: Garuda `GA`, Singapore Airlines `SQ`, Batik Air `ID`,
  Batik Air Malaysia `OD`, Cathay Pacific `CX`, Malaysia Airlines `MH`,
  Qantas `QF`, Scoot `TR`, Emirates `EK`.
- `stops=0` for direct only. For one-way trips use `type=ONEWAY` and drop `return`.
- Keep `lang=en-us`. The script below expects English text and 12-hour times.

The script reads page 1 (sorted cheapest first) and flags the flights where the
outbound **arrives** inside window A and the return **departs** inside window B.
Set `A` and `B` on the first line; use `[0,24]` for "no limit".

```js
(async()=>{const A=[10,14],B=[10,14];
for(let i=0;i<30&&!/Showing \d+ results/.test(document.body.innerText);i++)await new Promise(r=>setTimeout(r,500));
await new Promise(r=>setTimeout(r,1000));
const t=document.body.innerText;
const h=s=>{let[x,ap]=s.split(' ');let[H,M]=x.split(':').map(Number);if(ap=='PM'&&H!=12)H+=12;if(ap=='AM'&&H==12)H=0;return H+M/60};
const inW=(v,w)=>v>=w[0]&&v<=w[1];
const rows=t.split(/Flight option \d+ of \d+/).slice(1).map(b=>{
 const L=b.split('\n').map(s=>s.trim()).filter(Boolean);
 const tm=L.filter(x=>/^\d{1,2}:\d\d [AP]M$/.test(x));
 const pr=L.find(x=>/^[A-Z]{3}\s?[\d,.]+$/.test(x)||/^[$€£¥₹][\d,.]+$/.test(x));
 const al=L.find((x,i)=>i>0&&/^[A-Z][a-zA-Z ,]+$/.test(x)&&!/Direct|Cheapest|Fastest|Best|Flexible|Fare|View|Basic|Standard|Economy|Business|First|Premium|No other|Light|Value|Classic|Lite|Saver|Flex|Stop|Super|Promo|Elite|Comfort/.test(x));
 const ok=tm.length>=4&&inW(h(tm[1]),A)&&inW(h(tm[2]),B);
 return {s:tm.slice(0,4).join(' ')+' | '+al+' | '+pr,ok}});
const m=rows.filter(r=>r.ok);
return (t.match(/Showing \d+ results/)||['NO RESULTS'])[0]
 +'\n cheapest: '+(rows[0]?.s||'-')
 +'\n fits times: '+(m.slice(0,3).map(r=>r.s).join(' || ')||'none on page 1')})()
```

Times are listed as out-departure, out-arrival, back-departure, back-arrival.
If nothing on page 1 fits, scroll down or add `&depTimeInt=...` filters, but
check that the site kept them.

Send the whole script with each call. Don't store it on the site (for example
in `localStorage`) and run it from there: the site's own scripts could change
it.

---

## Google Flights (worldwide, quick price check)

Easiest with a plain-language query:

```
https://www.google.com/travel/flights?q=Flights%20from%20SIN%20to%20SYD%20on%202027-03-18%20returning%202027-03-22%20nonstop&curr=SGD&hl=en
```

Read it with `get_page_text`. It's good for finding which airlines fly a route
and the cheapest dates. It often shows "Price unavailable" for full-service
airlines (e.g. Garuda, Singapore Airlines). Don't treat that as "no flight".

---

## tiket.com (Indonesia; often cheapest for Indonesian airlines)

One-way searches. Price a return trip as two searches and add them up.

```
https://www.tiket.com/en-id/flights/search?d=CGK&a=DPS&date=2027-03-18&adult=1&child=0&infant=0&class=economy&dType=AIRPORT&aType=AIRPORT&type=depart&flexiFare=true
```

`class`: `economy` or `business`. Wait about 8 s after loading, then read the
cards around each airline name. Edit the airline list as needed:

```js
const L=document.body.innerText.split('\n').map(s=>s.trim()).filter(Boolean);
L.map((x,i)=>/^(Garuda Indonesia|Batik Air.*|Singapore Airlines|Cathay Pacific)$/.test(x)?L.slice(i,i+12).join(' '):null)
 .filter(x=>x&&/Direct/.test(x)).join('\n')
```

Notes:
- Prices can be shown "after cashback" with the normal price crossed out.
  Report the price shown, and say it includes the site's own discount.
- Scrolling the whole list in a loop can freeze the tab. Read the first
  screen, then scroll a few times by hand if needed.
- If the page says "No flights" or the route isn't found, check the codes.

---

## Traveloka (Indonesia and Southeast Asia)

Search pages often stall when driven by scripts, and many promo codes are
app-only. Use Traveloka mainly for its promo page
(`https://www.traveloka.com/en-id/promotion`). Only use it for prices if the
other sites fail.

---

## Other regional sites

Use the user's local site if they name one. Otherwise use Booking.com and
Google Flights. Before using a site:
1. Do one search by hand through the page to get the results URL pattern.
2. Run `get_page_text` once to see how the results text is laid out.
3. Write a small script in the style above that finds airline, times and price.
