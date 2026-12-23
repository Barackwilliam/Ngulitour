# CLAUDE.md — NGULI Treks & Safari Ltd (website)

Faili hili ni "kumbukumbu" ya project. Linasomwa kiotomatiki mwanzoni mwa kila session. Ni chanzo kikuu cha ukweli kuhusu project hii: lisome kwanza, liamini, na liweke likiwa sahihi.

## 🔒 Sheria za kudumu (Claude: soma na fuata hizi kila session)

### A. Mwanzo wa session
- Soma faili hili lote kabla ya kufanya kitu chochote.
- Kama faili limejazwa: eleza kwa mistari 3-5 hali ilivyo sasa na hatua inayofuata, kisha uliza tuanze na nini. Usianze kazi kabla ya jibu.
- Usisome files nyingi bila sababu. Soma tu zinazohitajika kwa kazi iliyopo, ili kuokoa token.

### B. Wakati wa kazi
- Fuata Maamuzi muhimu na Conventions zilizo hapa chini. Usizijadili upya bila sababu.
- Ukitaka kufanya kitu kinachopingana na faili hili, uliza kwanza.
- Kabla ya mabadiliko makubwa (kufuta files, kubadilisha database schema, kubadilisha stack, ku-install dependencies mpya), eleza mpango kwa ufupi na usubiri ukubaliwe.
- Kazi ikiwa na hatua nyingi, fanya hatua moja baada ya nyingine na uthibitishe kila moja inafanya kazi.
- Majibu yawe mafupi na ya moja kwa moja. Okoa token: maudhui marefu yaandikwe na ChatGPT kwa kufuata `content-prompts/README.md`, si na Claude; screenshots chache tu.

### C. Ku-update faili hili (kiotomatiki)
- Kila unapokamilisha kazi kamili, update faili hili KABLA ya ku-commit, na mabadiliko yake yaingie kwenye commit ile ile.
- Sehemu za ku-update: Hali ilivyo sasa, Hatua zinazofuata, Maamuzi muhimu, Bugs zinazojulikana, na Stack / Muundo / Commands / Env vars zikibadilika.
- Usi-update kwa kila badiliko dogo. Ukiambiwa "tumemaliza": update ya mwisho, commit, push, kisha onyesha kwa ufupi ulichobadilisha.

### D. Ubora wa faili hili
- Andika hali ya sasa tu, sio historia. Lisizidi mistari ~200.
- KAMWE usiweke password, API keys, tokens, au data binafsi humu.

### E. Git
- Commit messages wazi: `feat: …`, `fix: …`, `docs: …`.
- Usi-commit `.env`, `db.sqlite3`, `media/`, `staticfiles/` au files zenye siri.

## 📌 Project ni nini
Website ya **NGULI TREKS & SAFARI LTD**, DMC ya Kitanzania (Kiusa, Moshi, Kilimanjaro): safaris, Kilimanjaro, Mount Meru, Zanzibar, day trips, utamaduni na safari maalum (tailor-made), kwa wasafiri na mawakala wa nje. Lengo: mgeni apate safari na awasiliane (WhatsApp, simu, email). Imetengenezwa na JamiiTek; design imetoka kwenye project ya Kili Wild Adventure (repo tofauti, isiguswe). Domain iliyo live: **www.nguliadventures.com** (ngulitours.com ndiyo ya awali).

## 🛠️ Tech stack
- **Lugha:** Python 3.12, Django templates, CSS na JS za kawaida (hakuna build step)
- **Backend:** Django 5.2 (app moja: `tours`); admin ni `django-unfold` yenye design ya NGULI
- **Database:** Supabase Postgres (`DATABASE_URL`); SQLite local
- **Picha:** Supabase Storage (S3 API, `django-storages`); `media/` local
- **Hosting:** Render (`build.sh`, `gunicorn config.wsgi`), static kupitia WhiteNoise
- **Huduma za nje:** WhatsApp links, Supabase, Google Fonts; email (SMTP) ni hiari

## 📁 Muundo wa project
```
config/settings.py      # env vars, brand (SITE_NAME, BRAND_MAIN, mawasiliano), storage, cache, email
tours/models.py         # Category (familia 8), Package (+ pages M2M), Destination (+ region), FAQ, Page (slug ya ngazi: hub/child), Enquiry, Review, Blog
tours/views.py          # home, page_router (catch-all: Page → category → redirect → 404), render_page (landing/text), enquiry, faqs
tours/redirects.py      # PATH_REDIRECTS (URL za zamani → 301), CATEGORY_HUBS (familia → ukurasa hub), PAGE_ALIASES
tours/showcase.py       # data ya home: ramani inayoongea, summit story (ZONES), WILDLIFE
tours/context_processors.py   # MENU (mega-menu kutoka Pages za DB), mawasiliano, SHOW_PRICES, GA4
tours/templatetags/tours_extras.py   # builtins: usd, wa_link, md, hub_url, split
tours/management/commands/import_content.py   # kuingiza JSON (tours, destinations, faqs, pages, gallery, blog)
content/                # JSON za maudhui + content/photos/ (client/ = picha za mteja, Desemba 2026); updates/ = JSON za kubadilisha picha chache tu
content-prompts/README.md   # maelekezo ya ChatGPT + muundo wa JSON
templates/              # base.html (mega-menu, drawer accordion, footer, cookie bar), tours/landing.html (hub/child pages), page.html (maandishi), _enquiry_form.html (traveller/B2B), _lang.html
templates/admin/        # login.html (login maalum ya NGULI), index.html (dashboard); data yake: dashboard_callback kwenye tours/admin.py
static/                 # css/site.css, css/admin.css (sura ya admin), js/site.js, js/admin.js (bottom bar ya admin kwenye simu), img/ (logo, hero, slides, zones, wild, map, why)
```

## ▶️ Jinsi ya ku-run
```
pip install -r requirements.txt
cp env.example .env                  # DJANGO_DEBUG=True kwa local
python manage.py migrate
python manage.py import_content      # au: import_content content/<faili>.json [--refresh-images]
python manage.py createsuperuser
python manage.py runserver
python manage.py test tours          # tests 15
```

## 🔑 Environment variables
- `DJANGO_DEBUG`, `DJANGO_SECRET_KEY`, `ALLOWED_HOSTS` (default ina ngulitours.com)
- `DATABASE_URL`, `DB_CONN_MAX_AGE`, `DB_SSLMODE`
- `SUPABASE_PROJECT_REF`, `SUPABASE_BUCKET` (default `nguli`), `SUPABASE_S3_REGION`, `SUPABASE_S3_ACCESS_KEY_ID`, `SUPABASE_S3_SECRET_ACCESS_KEY`
- `SITE_NAME`, `BRAND_MAIN`, `BRAND_SUB`, `SITE_TAGLINE`, `LOCATION`
- `WHATSAPP_NUMBER`, `CONTACT_PHONE`, `OFFICE_PHONE`, `CONTACT_EMAIL`, `INSTAGRAM_URL`, `FACEBOOK_URL`, `TRIPADVISOR_URL` (social zikiwa tupu hazionekani)
- `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS`, `DEFAULT_FROM_EMAIL`, `ENQUIRY_EMAIL` (hiari)
- `OFFICE_PHONE_2`, `SHOW_PRICES` (default False = "Price on request"), `SITE_URL` (canonical/sitemap), `GA4_ID`, `GOOGLE_SITE_VERIFICATION`
- `CACHE_DIR` (hiari)

## 🧭 Maamuzi muhimu
- Design ni ile ile ya Kili Wild (hero ya kadi za kuteleza, summit story, ramani, hero za kila ukurasa), kwa sababu mteja aliipenda.
- Hakuna picha wala data maalum za Kili Wild.
- Maandishi ya mteja (documents mbili: content + blueprint) ndiyo chanzo; URL zinafuata blueprint, za zamani zinapelekwa kwa 301 (`redirects.py`).
- Bei hazionyeshwi (`SHOW_PRICES=False`): kila safari ni "Price on request"; data ya bei imebaki kwenye DB.
- Hakuna Kiswahili kwenye site ya umma (mteja aliomba); language switcher ya Google Translate inapakiwa tu mgeni akichagua lugha.
- Booking Conditions, Terms na Privacy ni maandishi ya audit ya mteja (Desemba 2026): 30% deposit, salio wiki 3 kabla, cash USD ukifika kama imekubaliwa kwa maandishi. Usichapishe asilimia za cancellation bila mteja kuidhinisha.
- Maneno ya kuepuka (audit): "best success rate", "24/7", "untouched", "ideal/best acclimatization", ahadi ya kufika kileleni. "Over 15 years" ni uzoefu wa timu, si umri wa kampuni.
- "Why travel with NGULI": maandishi kamili ni Page `why-travel-with-nguli`; kadi 5 fupi (home/about) ni `WHY_US` kwenye `tours/views.py`.
- Maana ya jina NGULI (neno la Kiswahili: expert/master) na nguzo 5 ziko kwenye `about.html` (#our-name); home ina sentensi moja na link.
- Picha za mteja: za watoto hutumika tu mteja akithibitisha ruhusa (zilizopo zimeruhusiwa); hazitumiki za AI wala zisizo na uhakika wa chanzo; GPS/EXIF huondolewa.
- Kwenye body ya Page, `{email}` inageuka `CONTACT_EMAIL`, ili email iwe moja kila mahali.
- Maudhui yanaingizwa kwa JSON (`import_content`) yaliyoandikwa na ChatGPT, ili kuokoa token za Claude.
- Kurasa zote za maudhui ni `Page` (slug ya ngazi, mf. `kilimanjaro-climbing/machame-route`) kwenye catch-all `<path:path>/`; `layout` landing = hub/child yenye tours, destinations, FAQ, fomu; text = legal/maandishi. Familia (`Category`) ina-redirect kwenye hub yake.
- Tours zinaonekana kwenye ukurasa kupitia `Package.pages` au familia ya hub.
- Fomu (traveller/B2B) zinahifadhiwa kama `Enquiry` (admin → Enquiries) na kutumwa email ikiwa SMTP ipo; `csrf_exempt` + honeypot kwa sababu kurasa zina cache.
- GA4 inapakiwa tu baada ya mgeni kukubali cookies.
- Reviews ni za kweli tu; hakuna review za kubuni.
- Mega-menu (sehemu 8) inajengwa kutoka Pages zilizopo; ukurasa usiokuwepo haujitokezi. Sidebar (accordion) inaanza chini ya 1240px.
- Makala za blog zinaandikwa na ChatGPT/mteja; categories zinaundwa zenyewe wakati wa import.
- Admin ni django-unfold (sidebar na menu kwenye `UNFOLD` ya settings.py) yenye rangi/fonts za NGULI, ili mteja ahariri kwa urahisi na kwa muonekano mzuri. Render ni Python 3.12: unfold imefungwa kwenye 0.110.1 (0.111+ inahitaji Python 3.13).

## 📐 Conventions
- **Naming:** snake_case (Python), kebab-case CSS, `data-*` kwa JS
- **Lugha ya UI:** Kiingereza tu (hakuna Kiswahili kwenye site ya umma)
- **Git workflow:** Render inadeploy kutoka `main`; kazi kubwa kwenye branch hadi mwenye project aidhinishe; tests zipite kabla ya commit
- **Epuka:** kugusa repo ya `kiliwild`; picha au maandishi ya Kili Wild; siri kwenye code; herufi za outline zisizosomeka; blur nzito juu ya picha

## ✅ Hali ilivyo sasa
Imekamilika (v2 iko `main`; marekebisho ya audit yako kwenye branch `claude/gracious-mccarthy-s39u94`):
- Marekebisho ya maandishi ya audit ya mteja + ukurasa wa Why Travel with NGULI
- Picha mpya za mteja kwenye kurasa 19, destinations 3, tours 2, gallery 30 na About; sehemu ya maana ya jina
- Maandishi ya mteja kila mahali: home mpya (H1, quick enquiry, sehemu 17), about (founders), contact, FAQ 29, kurasa 4 za legal, makala 6
- Pages 71 (hubs 11 + children: routes 6 za Kili, safaris 10, hikes, Zanzibar, day trips, culture, DMC 8, conservation, beyond tourism), destinations 23 (north/south/west/coast)
- Mega-menu, drawer accordion, footer mpya, language switcher, cookie bar + GA4, canonical/schema/sitemap ya Pages, redirects 301
- Fomu za traveller na B2B → Enquiry (admin) + email; ukurasa wa thank-you
- Deploy ya v1: Render (ngulitour.onrender.com) + Supabase

## 🐛 Bugs zinazojulikana
- Render free: site inalala baada ya dakika 15 bila wageni (ombi la kwanza ~30-50s).
- Picha zisizolingana na sehemu (bado hazijapatikana): Chemka, Stone Town, Spice Tours, Mount Meru, Oldonyo Lengai, Hadzabe/Datoga, Western circuit, Ruaha, Nyerere, Pangani, Usambara. Lake Chala ni sahihi lakini ndogo (original inahitajika).
- Picha zilizozuiliwa hadi mteja athibitishe chanzo au ruhusa: Ryan Pyle, Mh. Muhongo, na zinazoonekana za mtandaoni (Serengeti, Ndutu, Ruaha, Tanganyika, Usambara, Pangani n.k.).
- Mteja hapati email ya uthibitisho baada ya kutuma enquiry (audit iliomba; inahitaji SMTP).
- Kurasa nyingi za routes/safaris bado hazina tours zake (zinasubiri JSON za V1–V7).
- Mteja hajatoa: email/website/anwani ya posta (tunatumia info@ngulitours.com), reviews halisi, maudhui ya Beyond Tourism.

## 🎯 Hatua zinazofuata (kwa kipaumbele)
1. Aidhinisha branch ya audit → merge `main`; kisha CMD: `py manage.py import_content` kwa tours, samples, faqs, destinations, site-pages na client-text (inafuta edits za admin kwenye maandishi hayo), kisha `py manage.py import_content content\updates\photos-2026-12.json --refresh-images` (inabadilisha picha za kurasa hizo tu)
2. Tours za V1–V7 kwa ChatGPT (`content-prompts/README.md`), kisha `import_content content\tours-v1.json` …
3. Mteja: email sahihi (`CONTACT_EMAIL`), vyeo vya Derick na Francis, "15 years", deposit 30%, uthibitisho wa picha zilizozuiliwa, picha za sehemu zilizobaki, reviews halisi, SMTP
4. `SITE_URL=https://www.nguliadventures.com`, Search Console (`GOOGLE_SITE_VERIFICATION`), `GA4_ID`

Ilisasishwa mwisho: 2026-12-23
