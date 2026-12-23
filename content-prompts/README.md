# Maelekezo ya kutengeneza maudhui kwa ChatGPT

Website inapata maudhui yake kutoka kwenye faili za JSON zilizo kwenye `content/`.
Ili kuongeza maudhui mapya:

1. Nakili **prompt** ya aina unayotaka (tours, destinations, faqs, pages, blog) kutoka hapa chini.
2. Mpe ChatGPT, pamoja na taarifa za mteja (document, bei, itinerary zake).
3. ChatGPT atakurudishia JSON. Ihifadhi kama faili jipya ndani ya `content/`, mfano `content/kilimanjaro-routes.json`.
4. Kama kuna picha, ziweke ndani ya `content/photos/` kwa jina lile lile lililoandikwa kwenye `"image"`.
5. Ingiza kwenye website:

```
py manage.py import_content content\tours-t1.json
```

Command hiyo:
- **Inaongeza** vitu vipya na **kusasisha** vilivyopo, kwa kutumia `slug` (kwa FAQ ni swali lenyewe).
- Haifuti chochote, kwa hiyo unaweza kuiendesha mara nyingi bila tatizo.
- Picha zilizopakiwa kwenye admin hazibadilishwi, isipokuwa ukiongeza `--refresh-images`.
- Kubadilisha picha chache tu bila kugusa nyingine: `python manage.py import_content content/updates/photos-2026-12.json --refresh-images` (faili za `content/updates/` haziingizwi zenyewe).

Endesha kutoka CMD ya kompyuta yako, `.env` ikiwa inaelekeza Supabase. Site inaonyesha mabadiliko ndani ya dakika 10 (cache).

Kila sehemu hapa chini ina **maombi tayari** (T1, D1, F1, P1, B1 …): huhitaji kuandika orodha mwenyewe. Kama mteja ametuma bei au itinerary yake, iongeze mwisho wa ombi: `Extra information from the client: ...`

Mifano kamili iko tayari kwenye `content/tours.json`, `content/destinations.json`, `content/faqs.json` na `content/samples.json`. Ukitaka ChatGPT aige mtindo, mpe moja wapo kama mfano.

---

## Kanuni za jumla (weka mwanzoni mwa kila prompt)

```
You are writing website content for NGULI TREKS & SAFARI LTD, a 100% Tanzanian-owned Destination Management
Company (DMC) based in Kiusa, Moshi, Kilimanjaro, Tanzania. Audience: international travellers and overseas travel
agencies. Tone: warm, professional, trustworthy, specific – never generic marketing fluff. Use British/international
English. Facts must be correct for Tanzania (park names, altitudes, distances, seasons). Do not invent awards,
years of experience, reviews, staff names or prices that I have not given you – leave price fields null if unknown.
Reply with ONE valid JSON object only, no explanations, no markdown code fences.
```

---

## 1. Tours (itineraries)

```
Create tour itineraries as JSON in exactly this structure:

{"tours": [
  {
    "slug": "7-day-machame-route",              // lowercase-with-dashes, unique, starts with the number of days
    "category": "kilimanjaro",                  // ONE of: tanzania-safaris, kilimanjaro, mount-meru, zanzibar,
                                                //         day-trips, cultural-tours, combined-tours, mountain-hikes
    "title": "7-Day Machame Route",
    "subtitle": "A scenic and popular Kilimanjaro climb",   // one short line
    "badge": "Most popular",                    // optional short label, or ""
    "duration_days": 7,
    "nights": 6,
    "summary": "1–2 sentences for cards and Google.",
    "why": "One sentence: why choose this trip.",
    "overview": ["Paragraph 1 (60–90 words)", "Paragraph 2", "Paragraph 3"],
    "highlights": ["4–6 short highlights"],
    "difficulty": "challenging",                // easy | moderate | challenging | demanding
    "best_time": "When to go, one sentence",
    "max_altitude": "5,895m – Uhuru Peak",      // mountains only, else ""
    "accommodation": "Mountain tents",
    "best_for": "Who this trip suits",
    "start_point": "Moshi",
    "end_point": "Moshi",
    "meals": "All meals on the mountain",
    "transport": "Private transfers to and from the park gate",
    "price_from": null,                         // keep null: the site shows "Price on request"
    "price_note": "per person · group of 4–6",
    "price_tiers": [],                          // or [{"group_size": "2 people", "price": 2050, "is_best": false}, ...]
    "tips_note": "Crew tips are not included – we will advise you on the usual amounts.",
    "is_featured": false,                       // true = shown on the home page
    "sort_order": 10,                           // lower comes first in its category
    "image": "7-day-machame-route.jpg",         // file name in content/photos/, or "" for none
    "destinations": ["kilimanjaro", "moshi"],   // slugs of destination pages this tour visits
    "pages": ["kilimanjaro-climbing/machame-route"],   // website pages that should list this tour (see list below)
    "itinerary": [
      {"day_label": "Day 1", "title": "Machame Gate to Machame Camp",
       "description": "60–100 words: what happens this day",
       "elevation": 3000,                       // metres where you sleep, number or null
       "distance": "11 km", "hike_time": "5–7 hours", "habitat": "Rainforest",
       "accommodation": "Machame Camp (tent)", "meals": "B, L, D"}
    ],
    "inclusions": ["What is included, one item per line"],
    "exclusions": ["What is not included"],
    "seo_title": "Max 60 characters",
    "seo_description": "Max 155 characters"
  }
]}

```

### Maombi tayari ya Tours

Nakili prompt hapo juu (pamoja na **Kanuni za jumla**), kisha ongeza ombi **moja** kati ya haya mwishoni. Ombi moja kwa wakati ili ChatGPT asikatishe jibu. Hifadhi kila jibu kwa jina lililoandikwa.

**T1 – Kilimanjaro (1)** → hifadhi kama `content\tours-t1.json`

```
Write these tours (category kilimanjaro): 6-Day Umbwe Route, 8-Day Shira Route.
Leave price_from null and price_tiers [] – the client will add prices.
Tour slugs that already exist (do NOT reuse them): 7-day-machame-route, 8-day-lemosho-route, 7-day-lemosho-route, 6-day-marangu-route, 5-day-marangu-route, 7-day-rongai-route, 4-day-mount-meru, 3-day-mount-meru, 11-day-meru-kilimanjaro-climb, 3-day-tanzania-safari, 4-day-serengeti-ngorongoro-safari, 5-day-tanzania-safari, 4-day-zanzibar-beach-holiday, materuni-waterfalls-coffee-tour, maasai-village-cultural-day
Destination slugs you may use in "destinations": kilimanjaro, mount-meru, serengeti, ngorongoro, tarangire, lake-manyara, arusha, moshi (plus any slug you create in a destinations batch).
```

**T2 – Kilimanjaro (2)** → hifadhi kama `content\tours-t2.json`

```
Write these tours (category kilimanjaro): 9-Day Northern Circuit Route, 6-Day Machame Route.
Leave price_from null and price_tiers [].
Tour slugs that already exist (do NOT reuse them): 7-day-machame-route, 8-day-lemosho-route, 7-day-lemosho-route, 6-day-marangu-route, 5-day-marangu-route, 7-day-rongai-route, 4-day-mount-meru, 3-day-mount-meru, 11-day-meru-kilimanjaro-climb, 3-day-tanzania-safari, 4-day-serengeti-ngorongoro-safari, 5-day-tanzania-safari, 4-day-zanzibar-beach-holiday, materuni-waterfalls-coffee-tour, maasai-village-cultural-day
Destination slugs you may use in "destinations": kilimanjaro, mount-meru, serengeti, ngorongoro, tarangire, lake-manyara, arusha, moshi (plus any slug you create in a destinations batch).
```

**T3 – Meru na day trips** → hifadhi kama `content\tours-t3.json`

```
Write these tours: 5-Day Mount Meru Trek with Little Meru (category mount-meru), Kilimanjaro Day Hike to Mandara Hut (category day-trips), Chemka Hot Springs Day Trip from Moshi (category day-trips), Arusha National Park Day Trip with canoeing on Momella Lakes (category day-trips).
Leave prices null.
Tour slugs that already exist (do NOT reuse them): 7-day-machame-route, 8-day-lemosho-route, 7-day-lemosho-route, 6-day-marangu-route, 5-day-marangu-route, 7-day-rongai-route, 4-day-mount-meru, 3-day-mount-meru, 11-day-meru-kilimanjaro-climb, 3-day-tanzania-safari, 4-day-serengeti-ngorongoro-safari, 5-day-tanzania-safari, 4-day-zanzibar-beach-holiday, materuni-waterfalls-coffee-tour, maasai-village-cultural-day
Destination slugs you may use in "destinations": kilimanjaro, mount-meru, serengeti, ngorongoro, tarangire, lake-manyara, arusha, moshi (plus any slug you create in a destinations batch).
```

**T4 – Safaris (1)** → hifadhi kama `content\tours-t4.json`

```
Write these tours (category tanzania-safaris): 2-Day Tarangire & Ngorongoro Safari, 6-Day Great Migration Safari (explain how the camp location follows the herds by season).
Leave prices null.
Tour slugs that already exist (do NOT reuse them): 7-day-machame-route, 8-day-lemosho-route, 7-day-lemosho-route, 6-day-marangu-route, 5-day-marangu-route, 7-day-rongai-route, 4-day-mount-meru, 3-day-mount-meru, 11-day-meru-kilimanjaro-climb, 3-day-tanzania-safari, 4-day-serengeti-ngorongoro-safari, 5-day-tanzania-safari, 4-day-zanzibar-beach-holiday, materuni-waterfalls-coffee-tour, maasai-village-cultural-day
Destination slugs you may use in "destinations": kilimanjaro, mount-meru, serengeti, ngorongoro, tarangire, lake-manyara, arusha, moshi (plus any slug you create in a destinations batch).
```

**T5 – Safaris (2)** → hifadhi kama `content\tours-t5.json`

```
Write these tours (category tanzania-safaris): 7-Day Northern Circuit Safari (Tarangire, Lake Manyara, Serengeti, Ngorongoro), 4-Day Nyerere (Selous) & Mikumi Safari from Dar es Salaam.
Leave prices null.
Tour slugs that already exist (do NOT reuse them): 7-day-machame-route, 8-day-lemosho-route, 7-day-lemosho-route, 6-day-marangu-route, 5-day-marangu-route, 7-day-rongai-route, 4-day-mount-meru, 3-day-mount-meru, 11-day-meru-kilimanjaro-climb, 3-day-tanzania-safari, 4-day-serengeti-ngorongoro-safari, 5-day-tanzania-safari, 4-day-zanzibar-beach-holiday, materuni-waterfalls-coffee-tour, maasai-village-cultural-day
Destination slugs you may use in "destinations": kilimanjaro, mount-meru, serengeti, ngorongoro, tarangire, lake-manyara, arusha, moshi (plus any slug you create in a destinations batch).
```

**T6 – Combined tours** → hifadhi kama `content\tours-t6.json`

```
Write these tours (category combined-tours): 10-Day Safari & Zanzibar Beach, 14-Day Kilimanjaro (Machame), Safari & Zanzibar.
Leave prices null.
Tour slugs that already exist (do NOT reuse them): 7-day-machame-route, 8-day-lemosho-route, 7-day-lemosho-route, 6-day-marangu-route, 5-day-marangu-route, 7-day-rongai-route, 4-day-mount-meru, 3-day-mount-meru, 11-day-meru-kilimanjaro-climb, 3-day-tanzania-safari, 4-day-serengeti-ngorongoro-safari, 5-day-tanzania-safari, 4-day-zanzibar-beach-holiday, materuni-waterfalls-coffee-tour, maasai-village-cultural-day
Destination slugs you may use in "destinations": kilimanjaro, mount-meru, serengeti, ngorongoro, tarangire, lake-manyara, arusha, moshi (plus any slug you create in a destinations batch).
```

**T7 – Zanzibar** → hifadhi kama `content\tours-t7.json`

```
Write these tours (category zanzibar): Stone Town & Spice Farm Day Tour, Safari Blue Day Trip (Menai Bay), 7-Day Zanzibar Honeymoon.
Leave prices null.
Tour slugs that already exist (do NOT reuse them): 7-day-machame-route, 8-day-lemosho-route, 7-day-lemosho-route, 6-day-marangu-route, 5-day-marangu-route, 7-day-rongai-route, 4-day-mount-meru, 3-day-mount-meru, 11-day-meru-kilimanjaro-climb, 3-day-tanzania-safari, 4-day-serengeti-ngorongoro-safari, 5-day-tanzania-safari, 4-day-zanzibar-beach-holiday, materuni-waterfalls-coffee-tour, maasai-village-cultural-day
Destination slugs you may use in "destinations": kilimanjaro, mount-meru, serengeti, ngorongoro, tarangire, lake-manyara, arusha, moshi (plus any slug you create in a destinations batch).
```

**T8 – Culture** → hifadhi kama `content\tours-t8.json`

```
Write these tours (category cultural-tours): Mto wa Mbu Village Walk & Cultural Lunch, 2-Day Lake Eyasi Hadzabe & Datoga Experience, Chagga Living Museum & Marangu Village Tour.
Leave prices null.
Tour slugs that already exist (do NOT reuse them): 7-day-machame-route, 8-day-lemosho-route, 7-day-lemosho-route, 6-day-marangu-route, 5-day-marangu-route, 7-day-rongai-route, 4-day-mount-meru, 3-day-mount-meru, 11-day-meru-kilimanjaro-climb, 3-day-tanzania-safari, 4-day-serengeti-ngorongoro-safari, 5-day-tanzania-safari, 4-day-zanzibar-beach-holiday, materuni-waterfalls-coffee-tour, maasai-village-cultural-day
Destination slugs you may use in "destinations": kilimanjaro, mount-meru, serengeti, ngorongoro, tarangire, lake-manyara, arusha, moshi (plus any slug you create in a destinations batch).
```


### Maombi ya v2 (website mpya: kila tour inaunganishwa na ukurasa wake kwa `"pages"`)

Kanuni ni zile zile. Kwa kila ombi ongeza pia mistari hii mitatu mwishoni (orodha za sasa):

```
Leave all prices null. Every tour MUST have "pages" with one or more of these page slugs:
kilimanjaro-climbing/machame-route, kilimanjaro-climbing/lemosho-route, kilimanjaro-climbing/marangu-route, kilimanjaro-climbing/rongai-route, kilimanjaro-climbing/northern-circuit, kilimanjaro-climbing/umbwe-route, kilimanjaro-climbing/private-and-group-climbs, mount-meru-climbing, mountain-hikes/oldonyo-lengai, mountain-hikes/pare-mountains, mountain-hikes/usambara-mountains, safaris/northern-circuit, safaris/southern-circuit, safaris/western-tanzania, safaris/private-safari, safaris/joining-group-safari, safaris/luxury-safari, safaris/mid-range-safari, safaris/budget-camping-safari, safaris/family-and-honeymoon-safari, safaris/great-migration, zanzibar-holidays/beach-holidays, zanzibar-holidays/stone-town, zanzibar-holidays/spice-tours, zanzibar-holidays/combined-holidays, tanzania-day-trips/materuni-waterfalls, tanzania-day-trips/chemka-hot-springs, tanzania-day-trips/marangu-village, tanzania-day-trips/lake-chala, tanzania-day-trips/lake-jipe, cultural-tours/maasai-culture, cultural-tours/coffee-and-village, cultural-tours/hadzabe-and-datoga
Tour slugs that already exist (do NOT reuse): maasai-village-cultural-day, materuni-waterfalls-coffee-tour, 3-day-tanzania-safari, 4-day-mount-meru, 4-day-zanzibar-beach-holiday, 7-day-machame-route, 11-day-meru-kilimanjaro-climb, 3-day-mount-meru, 4-day-serengeti-ngorongoro-safari, 8-day-lemosho-route, 5-day-tanzania-safari, 6-day-marangu-route, 7-day-rongai-route, 7-day-lemosho-route, 5-day-marangu-route
Destination slugs: kilimanjaro, mount-meru, serengeti-national-park, ngorongoro-crater, arusha-national-park, mkomazi-national-park, tarangire-national-park, amani-nature-reserve, lake-manyara, tanga-and-pangani, zanzibar, mafia-and-pemba, saadani-national-park, arusha, mikumi-national-park, ruaha-national-park, nyerere-national-park, kitulo-national-park, katavi-national-park, moshi, gombe-stream-national-park, mahale-mountains-national-park, saanane-island-national-park
```

Tours 15 zilizopo tayari zinaonekana kwenye ukurasa wa familia yake; kuziweka kwenye ukurasa maalum (mf. Machame route) fanya kwenye admin: Tour → tab ya Key facts → Pages.

- **V1 – Kilimanjaro** → `content\tours-v1.json`: 6-Day Machame Route, 6-Day Rongai Route, 9-Day Northern Circuit, 6-Day Umbwe Route, 7-Day Umbwe Route.
- **V2 – Safari za kusini** → `content\tours-v2.json`: 4-Day Mikumi & Nyerere Fly-in Safari, 5-Day Ruaha Safari, 7-Day Southern Circuit (Mikumi, Ruaha, Nyerere).
- **V3 – Safari za magharibi + migration** → `content\tours-v3.json`: 5-Day Katavi Fly-in Safari, 6-Day Mahale Chimpanzee Safari, 3-Day Gombe Chimpanzee Trek, 7-Day Great Migration Safari (Serengeti).
- **V4 – Mountain hikes** → `content\tours-v4.json` (category mountain-hikes): 2-Day Oldonyo Lengai Night Climb, 3-Day Usambara Mountains Hike, 3-Day South Pare Mountains Hike.
- **V5 – Day trips** → `content\tours-v5.json` (category day-trips): Chemka Hot Springs Day Trip, Lake Chala Day Trip, Marangu Waterfalls & Chagga Village Day Trip, Lake Jipe Day Trip, Arusha National Park Day Trip.
- **V6 – Zanzibar** → `content\tours-v6.json`: Stone Town & Spice Farm Day Tour, 7-Day Safari & Zanzibar Beach Combo (category combined-tours), 10-Day Kilimanjaro & Zanzibar Combo (category combined-tours).
- **V7 – Off the beaten path** → `content\tours-v7.json`: 5-Day Mkomazi & Usambara Adventure, 4-Day Kitulo Plateau & Southern Highlands, 6-Day Saadani & Pangani Coast. Use the closest pages above.

### Reviews (za kweli tu)

Reviews hazibuniwi. Mteja akituma review halisi (TripAdvisor, Google, email), ziandikwe hivi na kuingizwa kwa `import_content`:

```
{"reviews": [{"name": "Anna, Germany", "trip": "7-Day Machame Route, March 2026", "rating": 5,
              "text": "The guest's own words", "source": "TripAdvisor", "source_url": ""}]}
```

---

## 2. Destinations (hifadhi, milima, maeneo)

```
Create destination pages as JSON in exactly this structure:

{"destinations": [
  {
    "slug": "ruaha",                            // lowercase-with-dashes, unique
    "name": "Ruaha National Park",
    "swahili": "Hifadhi ya Ruaha",              // Swahili name or meaning
    "kind": "park",                             // ONE of: region, park, mountain, zanzibar, town
    "tagline": "One short line",
    "intro": "Opening paragraph, 50–80 words",
    "body": ["Paragraph 2 (60–100 words)", "Paragraph 3"],
    "highlights": ["4–6 highlights"],
    "wildlife": ["Animals or things to see"],   // [] for towns
    "best_time": "One sentence",
    "size": "20,226 km²",                       // area or altitude
    "known_for": "Short phrase",
    "map_key": "",                              // leave ""
    "sort_order": 100,
    "image": "ruaha.jpg",                       // file in content/photos/, or ""
    "seo_title": "Max 60 characters",
    "seo_description": "Max 155 characters"
  }
]}

```

### Maombi tayari ya Destinations

Nakili prompt hapo juu (pamoja na **Kanuni za jumla**), kisha ongeza ombi **moja** kati ya haya mwishoni. Ombi moja kwa wakati ili ChatGPT asikatishe jibu. Hifadhi kila jibu kwa jina lililoandikwa.

**D1 – Southern & western parks** → hifadhi kama `content\dest-d1.json`

```
Write these destinations: Ruaha National Park, Nyerere National Park (Selous), Mikumi National Park, Katavi National Park.
Destination slugs that already exist (do NOT reuse them): kilimanjaro, mount-meru, serengeti, ngorongoro, tarangire, lake-manyara, arusha, moshi.
Use "image": "" – we will add photos later.
```

**D2 – Chimps & coast parks** → hifadhi kama `content\dest-d2.json`

```
Write these destinations: Gombe Stream National Park, Mahale Mountains National Park, Udzungwa Mountains National Park, Saadani National Park.
Destination slugs that already exist (do NOT reuse them): kilimanjaro, mount-meru, serengeti, ngorongoro, tarangire, lake-manyara, arusha, moshi.
Use "image": "" – we will add photos later.
```

**D3 – North beyond the classics** → hifadhi kama `content\dest-d3.json`

```
Write these destinations: Arusha National Park, Lake Natron & Ol Doinyo Lengai, Lake Eyasi, Mkomazi National Park.
Destination slugs that already exist (do NOT reuse them): kilimanjaro, mount-meru, serengeti, ngorongoro, tarangire, lake-manyara, arusha, moshi.
Use "image": "" – we will add photos later.
```

**D4 – Zanzibar** → hifadhi kama `content\dest-d4.json`

```
Write these destinations (kind zanzibar): Stone Town, Nungwi & Kendwa, Paje & Jambiani, Pemba Island.
Destination slugs that already exist (do NOT reuse them): kilimanjaro, mount-meru, serengeti, ngorongoro, tarangire, lake-manyara, arusha, moshi.
Use "image": "" – we will add photos later.
```

**D5 – Others** → hifadhi kama `content\dest-d5.json`

```
Write these destinations: Usambara Mountains (Lushoto), Lake Chala, Mafia Island, Rubondo Island & Lake Victoria.
Destination slugs that already exist (do NOT reuse them): kilimanjaro, mount-meru, serengeti, ngorongoro, tarangire, lake-manyara, arusha, moshi.
Use "image": "" – we will add photos later.
```

---

## 3. FAQs

```
Create FAQs as JSON in exactly this structure:

{"faqs": [
  {"category": "zanzibar",                      // same category list as tours
   "question": "Do I need a visa for Zanzibar?",
   "answer": "2–4 sentences.",
   "sort_order": 10}
]}

```

### Maombi tayari ya FAQs

Nakili prompt hapo juu (pamoja na **Kanuni za jumla**), kisha ongeza ombi **moja** kati ya haya mwishoni. Ombi moja kwa wakati ili ChatGPT asikatishe jibu. Hifadhi kila jibu kwa jina lililoandikwa.

**F1** → hifadhi kama `content\faqs-f1.json`

```
Write 7 FAQs for each of these categories: zanzibar, day-trips, cultural-tours.
Cover: visas and entry, best season, what to wear, safety, tipping, payments, how to book, children, dress code in villages and Stone Town.
```

**F2** → hifadhi kama `content\faqs-f2.json`

```
Write 5 FAQs for combined-tours and 4 more for mount-meru.
We already have FAQs on: Kilimanjaro difficulty, routes, altitude, gear, guides, tips; safari season, vehicles, park fees; Meru difficulty. Do not repeat those topics.
```

---

## 4. Pages (kurasa za maandishi: Booking Conditions, Privacy, Packing list, Tailor-made …)

Kila ukurasa unapatikana kwenye `/<slug>/` na unaonekana kwenye footer.

```
Create website pages as JSON in exactly this structure:

{"pages": [
  {
    "slug": "booking-conditions",               // becomes the address /booking-conditions/
    "title": "Booking Conditions",
    "subtitle": "One short line",
    "show_in_footer": true,
    "sort_order": 50,
    "image": "",
    "body": "Text in simple Markdown ONLY: '## Heading', '### Subheading', '- list item', '1. numbered item',
             '**bold**', '[link text](/contact/)'. Paragraphs separated by an empty line (write \n\n in JSON).",
    "seo_title": "Max 60 characters",
    "seo_description": "Max 155 characters"
  }
]}

```

### Maombi tayari ya Pages

Nakili prompt hapo juu (pamoja na **Kanuni za jumla**), kisha ongeza ombi **moja** kati ya haya mwishoni. Ombi moja kwa wakati ili ChatGPT asikatishe jibu. Hifadhi kila jibu kwa jina lililoandikwa.

**P1 – Booking Conditions** → hifadhi kama `content\pages-p1.json`

```
Write this page: Booking Conditions (slug booking-conditions, show_in_footer true).
Use these facts (DRAFT – the client will confirm): 30% deposit to confirm a booking; balance due 60 days before arrival; bookings made less than 60 days before arrival pay in full; payment by bank transfer or card (card fees paid by the guest); cancellation by the guest: more than 60 days before arrival – deposit kept, 59–30 days – 50% of the total, 29–8 days – 75%, 7 days or less / no-show – 100%; park fees already paid are non-refundable; travel insurance with medical evacuation is compulsory; prices may change if government park fees or taxes change.
Add a final line: "These conditions were last reviewed on 2026-12-10."
```

**P2 – Terms & Privacy** → hifadhi kama `content\pages-p2.json`

```
Write these pages (show_in_footer true): Terms & Conditions (slug terms-and-conditions), Privacy Policy (slug privacy-policy).
The website collects no accounts and no online payments; guests contact us by WhatsApp, phone and email; we keep enquiry details only to plan and run trips and never sell them. Governing law: United Republic of Tanzania.
Add a final line on each page: "Last reviewed on 2026-12-10."
```

**P3 – Travel info** → hifadhi kama `content\pages-p3.json`

```
Write these pages (show_in_footer true): Tanzania Visa & Entry Requirements (slug tanzania-visa-entry), Health & Vaccinations for Tanzania (slug health-and-vaccinations), Tipping Guide (slug tipping-guide).
Give guidance in general terms, tell readers to check the official Tanzania e-visa site and their doctor, and do not state exact visa fees or tip amounts as fixed facts – give typical ranges and say they can change.
```

> ⚠️ Kurasa za kisheria (Booking Conditions, Terms, Privacy) zipitiwe na mteja au mwanasheria kabla ya kwenda hewani.

---

## 5. Blog (makala)

Picha ya makala inaweza kuwa moja ya zilizopo `content/photos/` (mfano `kilimanjaro.jpg`, `safari-2.jpg`, `zanzibar.jpg`,
`gallery/nguli-40.jpg`) au mpya utakayoweka humo.

```
Write blog articles as JSON in exactly this structure:

{"blog": [
  {
    "slug": "best-time-for-a-tanzania-safari",   // lowercase-with-dashes, unique
    "title": "Best Time for a Tanzania Safari",
    "category": "Safari Guide",                    // ONE of: Tanzania Travel Guide, Safari Guide, Kilimanjaro, Mount Meru,
                                                   // Zanzibar, Wildlife, Culture, Conservation, Responsible Tourism,
                                                   // Travel Tips, Honeymoon, Family Travel, Tanzania News
    "author": "NGULI Team",
    "published": "2026-12-15",                     // YYYY-MM-DD
    "image": "safari-2.jpg",
    "image_alt": "Describe the photo for Google",
    "excerpt": "1–2 sentences",
    "body": "800–1,200 words in simple Markdown ONLY: '## Heading', '### Subheading', '- list item', '1. item',
             '**bold**', '[link text](/tours/7-day-machame-route/)'. Paragraphs separated by \n\n.
             Link naturally to 2–4 of our pages, e.g. /tours/<tour-slug>/, /destinations/<slug>/, /tanzania-safaris/,
             /kilimanjaro/, /zanzibar/, /contact/. End with a short paragraph inviting the reader to contact NGULI.",
    "related_tours": ["4-day-serengeti-ngorongoro-safari"],   // tour slugs that exist on the site
    "seo_title": "Max 60 characters",
    "seo_description": "Max 155 characters"
  }
]}

```

### Maombi tayari ya Blog

Nakili prompt hapo juu (pamoja na **Kanuni za jumla**), kisha ongeza ombi **moja** kati ya haya mwishoni. Ombi moja kwa wakati ili ChatGPT asikatishe jibu. Hifadhi kila jibu kwa jina lililoandikwa.

**B1 – Kilimanjaro** → hifadhi kama `content\blog-b1.json`

```
Write these articles (published dates 2026-12-12, 2026-12-19, 2026-12-26):
1. "Kilimanjaro Routes Compared: Which One Is Right for You?" (category Kilimanjaro)
2. "How to Train for Kilimanjaro: Fitness, Altitude & Mindset" (category Kilimanjaro)
3. "What Does It Really Cost to Climb Kilimanjaro?" (category Kilimanjaro) – explain the cost parts (park fees, crew, food, equipment, tips) without exact company prices.
Images: kilimanjaro.jpg, kili-2.jpg, kili-3.jpg
Existing tour slugs you can link to and use in related_tours: 7-day-machame-route, 8-day-lemosho-route, 7-day-lemosho-route, 6-day-marangu-route, 5-day-marangu-route, 7-day-rongai-route, 4-day-mount-meru, 3-day-mount-meru, 11-day-meru-kilimanjaro-climb, 3-day-tanzania-safari, 4-day-serengeti-ngorongoro-safari, 5-day-tanzania-safari, 4-day-zanzibar-beach-holiday, materuni-waterfalls-coffee-tour, maasai-village-cultural-day
Destination pages: /destinations/<slug>/ for kilimanjaro, mount-meru, serengeti, ngorongoro, tarangire, lake-manyara, arusha, moshi
```

**B2 – Safari** → hifadhi kama `content\blog-b2.json`

```
Write these articles (published 2027-01-02, 2027-01-09, 2027-01-16):
1. "The Great Migration Month by Month" (category Wildlife)
2. "Tanzania Safari Costs Explained" (category Safari Guide)
3. "Where to See the Big Five in Tanzania" (category Wildlife)
Images: safari-1.jpg, safari-2.jpg, safari-3.jpg
Existing tour slugs you can link to and use in related_tours: 7-day-machame-route, 8-day-lemosho-route, 7-day-lemosho-route, 6-day-marangu-route, 5-day-marangu-route, 7-day-rongai-route, 4-day-mount-meru, 3-day-mount-meru, 11-day-meru-kilimanjaro-climb, 3-day-tanzania-safari, 4-day-serengeti-ngorongoro-safari, 5-day-tanzania-safari, 4-day-zanzibar-beach-holiday, materuni-waterfalls-coffee-tour, maasai-village-cultural-day
Destination pages: /destinations/<slug>/ for kilimanjaro, mount-meru, serengeti, ngorongoro, tarangire, lake-manyara, arusha, moshi
```

**B3 – Zanzibar & honeymoon** → hifadhi kama `content\blog-b3.json`

```
Write these articles (published 2027-01-23, 2027-01-30, 2027-02-06):
1. "Zanzibar Beaches Compared: Nungwi, Kendwa, Paje and More" (category Zanzibar)
2. "Things to Do in Stone Town" (category Zanzibar)
3. "Planning a Safari and Beach Honeymoon in Tanzania" (category Honeymoon)
Images: zanzibar.jpg, combo.jpg, gallery/nguli-40.jpg
Existing tour slugs you can link to and use in related_tours: 7-day-machame-route, 8-day-lemosho-route, 7-day-lemosho-route, 6-day-marangu-route, 5-day-marangu-route, 7-day-rongai-route, 4-day-mount-meru, 3-day-mount-meru, 11-day-meru-kilimanjaro-climb, 3-day-tanzania-safari, 4-day-serengeti-ngorongoro-safari, 5-day-tanzania-safari, 4-day-zanzibar-beach-holiday, materuni-waterfalls-coffee-tour, maasai-village-cultural-day
Destination pages: /destinations/<slug>/ for kilimanjaro, mount-meru, serengeti, ngorongoro, tarangire, lake-manyara, arusha, moshi
```

**B4 – Meru & culture** → hifadhi kama `content\blog-b4.json`

```
Write these articles (published 2027-02-13, 2027-02-20, 2027-02-27):
1. "Mount Meru vs Kilimanjaro: Which Should You Climb?" (category Mount Meru)
2. "Materuni Waterfalls and Chagga Coffee: A Perfect Day from Moshi" (category Culture)
3. "Visiting a Maasai Village Respectfully" (category Responsible Tourism)
Images: meru.jpg, day-trip.jpg, culture.jpg
Existing tour slugs you can link to and use in related_tours: 7-day-machame-route, 8-day-lemosho-route, 7-day-lemosho-route, 6-day-marangu-route, 5-day-marangu-route, 7-day-rongai-route, 4-day-mount-meru, 3-day-mount-meru, 11-day-meru-kilimanjaro-climb, 3-day-tanzania-safari, 4-day-serengeti-ngorongoro-safari, 5-day-tanzania-safari, 4-day-zanzibar-beach-holiday, materuni-waterfalls-coffee-tour, maasai-village-cultural-day
Destination pages: /destinations/<slug>/ for kilimanjaro, mount-meru, serengeti, ngorongoro, tarangire, lake-manyara, arusha, moshi
```

## Kukagua JSON kabla ya kuingiza

Kama command italeta kosa kama `unknown section` au `category must be one of`, rekebisha JSON kama ujumbe unavyoeleza, kisha endesha tena.
Kukagua kama JSON iko sawa:

```
py -m json.tool content\tours-t1.json > nul && echo sawa
```

Picha: tours na destinations mpya zitatumia picha ya muda hadi uweke picha kwenye admin (au ndani ya `content\photos\` kisha `--refresh-images`).
