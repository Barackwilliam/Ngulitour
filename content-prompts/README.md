# Maelekezo ya kutengeneza maudhui kwa ChatGPT

Website inapata maudhui yake kutoka kwenye faili za JSON zilizo kwenye `content/`.
Ili kuongeza maudhui mapya:

1. Nakili **prompt** ya aina unayotaka (tours, destinations, faqs, pages, blog) kutoka hapa chini.
2. Mpe ChatGPT, pamoja na taarifa za mteja (document, bei, itinerary zake).
3. ChatGPT atakurudishia JSON. Ihifadhi kama faili jipya ndani ya `content/`, mfano `content/kilimanjaro-routes.json`.
4. Kama kuna picha, ziweke ndani ya `content/photos/` kwa jina lile lile lililoandikwa kwenye `"image"`.
5. Ingiza kwenye website:

```
python manage.py import_content content/kilimanjaro-routes.json
```

Command hiyo:
- **Inaongeza** vitu vipya na **kusasisha** vilivyopo, kwa kutumia `slug` (kwa FAQ ni swali lenyewe).
- Haifuti chochote, kwa hiyo unaweza kuiendesha mara nyingi bila tatizo.
- Picha zilizopakiwa kwenye admin hazibadilishwi, isipokuwa ukiongeza `--refresh-images`.

Kwenye Render, endesha command hiyo kwenye **Shell** ya service.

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
                                                //         day-trips, cultural-tours, combined-tours
    "title": "7-Day Machame Route",
    "subtitle": "The Whiskey Route – Roof of Africa, 5,895m",   // one short line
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
    "price_from": null,                         // number in USD per person, or null if not given
    "price_note": "per person · group of 4–6",
    "price_tiers": [],                          // or [{"group_size": "2 people", "price": 2050, "is_best": false}, ...]
    "tips_note": "Crew tips are not included – we will advise you on the usual amounts.",
    "is_featured": false,                       // true = shown on the home page
    "sort_order": 10,                           // lower comes first in its category
    "image": "7-day-machame-route.jpg",         // file name in content/photos/, or "" for none
    "destinations": ["kilimanjaro", "moshi"],   // slugs of destination pages this tour visits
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

Write these tours: [ORODHESHA HAPA, mfano: 6-Day Umbwe Route, 8-Day Shira Route, 9-Day Northern Circuit,
6-Day Great Migration Safari, 10-Day Safari + Zanzibar ...]
Extra information from the client: [BANDIKA HAPA bei, itinerary, malazi n.k.]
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

Write these destinations: [ORODHESHA HAPA, mfano: Ruaha, Nyerere, Mikumi, Katavi, Gombe, Mahale, Udzungwa,
Saadani, Mkomazi, Saa Nane, Ol Doinyo Lengai, Usambara Mountains, Pare Mountains, Stone Town, Nungwi, Kendwa,
Paje, Jambiani, Matemwe, Kizimkazi, Mafia Island, Tanga & Pangani, Lake Victoria, Lake Tanganyika]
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

Write 6–8 FAQs for each of these categories: [mfano: zanzibar, day-trips, cultural-tours]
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

Write these pages: [mfano: Booking Conditions, Terms & Conditions, Privacy Policy, Tailor-Made Trips]
Use these facts from the client: [BANDIKA HAPA: deposit %, balance deadline, cancellation scale, payment methods ...]
For legal pages follow Tanzanian law and add a final line: "These terms were last reviewed on [date]."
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

Write these articles: [ORODHESHA HAPA, mfano: "Kilimanjaro packing tips", "Great Migration month by month",
"Zanzibar beaches compared", "Tanzania safari costs explained" ...]
Existing tour slugs you can link to: [BANDIKA orodha ya slugs kutoka /tours/ au content/tours.json]
```

## Kukagua JSON kabla ya kuingiza

Kama command italeta kosa kama `unknown section` au `category must be one of`, rekebisha JSON kama ujumbe unavyoeleza, kisha endesha tena.
Kukagua kama JSON iko sawa:

```
python -m json.tool content/jina-la-faili.json > /dev/null && echo sawa
```
