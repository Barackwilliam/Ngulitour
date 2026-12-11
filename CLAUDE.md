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
Website ya **NGULI TREKS & SAFARI LTD**, DMC ya Kitanzania (Kiusa, Moshi, Kilimanjaro): safaris, Kilimanjaro, Mount Meru, Zanzibar, day trips, utamaduni na safari maalum (tailor-made), kwa wasafiri na mawakala wa nje. Lengo: mgeni apate safari na awasiliane (WhatsApp, simu, email). Imetengenezwa na JamiiTek; design imetoka kwenye project ya Kili Wild Adventure (repo tofauti, isiguswe). Domain: **www.ngulitours.com**.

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
tours/models.py         # Category (familia 7 za safari = URL), Package, PriceTier, ItineraryDay, Inclusion, Destination, FAQ, GalleryPhoto, Page, BlogCategory, BlogPost
tours/views.py          # kurasa; /<slug>/ = category au Page; DECK_SLUGS = kadi za hero ya home; WHY_US
tours/showcase.py       # data ya home: ramani inayoongea, summit story (ZONES), WILDLIFE
tours/context_processors.py   # menu (NAV_NOTES/NAV_SHORT/NAV_THUMBS), mawasiliano, footer_pages
tours/templatetags/tours_extras.py   # usd, wa_link, md (Markdown salama ya kurasa)
tours/management/commands/import_content.py   # kuingiza JSON (tours, destinations, faqs, pages, gallery, blog)
content/                # JSON za maudhui + content/photos/ (picha za tours, destinations, gallery)
content-prompts/README.md   # maelekezo ya ChatGPT + muundo wa JSON
templates/              # base.html (header, sidebar, footer), tours/ (kurasa + partials _hero_*, _cta, _summit, _wild, _map)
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
python manage.py test tours          # tests 9
```

## 🔑 Environment variables
- `DJANGO_DEBUG`, `DJANGO_SECRET_KEY`, `ALLOWED_HOSTS` (default ina ngulitours.com)
- `DATABASE_URL`, `DB_CONN_MAX_AGE`, `DB_SSLMODE`
- `SUPABASE_PROJECT_REF`, `SUPABASE_BUCKET` (default `nguli`), `SUPABASE_S3_REGION`, `SUPABASE_S3_ACCESS_KEY_ID`, `SUPABASE_S3_SECRET_ACCESS_KEY`
- `SITE_NAME`, `BRAND_MAIN`, `BRAND_SUB`, `SITE_TAGLINE`, `LOCATION`
- `WHATSAPP_NUMBER`, `CONTACT_PHONE`, `OFFICE_PHONE`, `CONTACT_EMAIL`, `INSTAGRAM_URL`, `FACEBOOK_URL`, `TRIPADVISOR_URL` (social zikiwa tupu hazionekani)
- `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS`, `DEFAULT_FROM_EMAIL`, `ENQUIRY_EMAIL` (hiari)
- `CACHE_DIR` (hiari)

## 🧭 Maamuzi muhimu
- Design ni ile ile ya Kili Wild (hero ya kadi za kuteleza, summit story, ramani, hero za kila ukurasa), kwa sababu mteja aliipenda.
- Hakuna picha wala data maalum za Kili Wild; maelezo ya njia/hifadhi tuliyoyatunga sisi yamehamishwa, bei ni za mfano (mteja atabadilisha).
- Maudhui yanaingizwa kwa JSON (`import_content`) yaliyoandikwa na ChatGPT, ili kuokoa token za Claude.
- Familia za safari ni `Category` na thamani yake ni URL (`/kilimanjaro/`, `/tanzania-safaris/` …); kurasa nyingine ni `Page` kwenye `/<slug>/`.
- Hatufuati document ya mteja neno kwa neno (mf. homepage ya sehemu 21, mega-menu kubwa): tunachagua kinachopendeza na kufanya kazi.
- Reviews ni za kweli tu; hakuna review za kubuni.
- Menu ya kompyuta ni fupi (familia + Blog + About + Contact); sidebar inaanza chini ya 1240px.
- Makala za blog zinaandikwa na ChatGPT/mteja; categories zinaundwa zenyewe wakati wa import.
- Admin ni django-unfold (sidebar na menu kwenye `UNFOLD` ya settings.py) yenye rangi/fonts za NGULI, ili mteja ahariri kwa urahisi na kwa muonekano mzuri. Render ni Python 3.12: unfold imefungwa kwenye 0.110.1 (0.111+ inahitaji Python 3.13).

## 📐 Conventions
- **Naming:** snake_case (Python), kebab-case CSS, `data-*` kwa JS
- **Lugha ya UI:** Kiingereza, lafudhi za Kiswahili (Karibu, Twende, majina ya wanyama)
- **Git workflow:** kazi kwenye `main` ya repo hii (Render inadeploy kutoka `main`); tests zipite kabla ya commit
- **Epuka:** kugusa repo ya `kiliwild`; picha au maandishi ya Kili Wild; siri kwenye code; herufi za outline zisizosomeka; blur nzito juu ya picha

## ✅ Hali ilivyo sasa
Imekamilika:
- Branding ya NGULI (logo, jina, mawasiliano, footer, schema.org); code ya Kili Wild imenakiliwa bila picha zake
- Familia 7 za safari, kurasa za category, tour, destination, gallery, about, contact, `/tours/`, kurasa za `Page`
- Maudhui ya mwanzo: tours 15 (Kilimanjaro 6, Meru 2, safari 3, combo 1, Zanzibar 1, day trip 1, culture 1), destinations 8, FAQ 19, ukurasa 1 (packing list)
- Picha 79 za NGULI: zimewekwa kwenye hero, kadi, kanda za mlima, wanyama, ramani na gallery
- Blog: `/blog/`, `/blog/category/<slug>/`, `/blog/<makala>/` (share, WhatsApp, tours zinazohusiana, schema), sehemu ya blog kwenye home, makala 1 ya mfano
- `import_content` + `content-prompts/README.md` (prompts 5 + maombi tayari: T1–T8 tours, D1–D5 destinations, F1–F2 FAQs, P1–P3 pages, B1–B4 blog)
- Deploy: Render (ngulitour.onrender.com) + Supabase (database + bucket `nguli`), maudhui yameingizwa
- Admin ya NGULI: login yenye picha, dashboard (takwimu, tiles za vitendo, tours/makala za karibuni), sidebar ya makundi, kuhariri kwa tabs, Pages zinahaririwa

## 🐛 Bugs zinazojulikana
- Render free: site inalala baada ya dakika 15 bila wageni (ombi la kwanza ~30-50s).
- Hakuna picha za Mount Meru wala Lake Manyara halisi (Meru inatumia picha ya muda).
- Bei ni za mfano.

## 🎯 Hatua zinazofuata (kwa kipaumbele)
1. Kuingiza maudhui ya ChatGPT kwa mpangilio wa maombi tayari (T1…B4) kutoka CMD: `py manage.py import_content content\<faili>.json`
2. Domain www.ngulitours.com (Render Custom Domains + DNS)
3. Maudhui kwa JSON (ChatGPT): routes nyingine za Kilimanjaro (Umbwe, Shira, Northern Circuit), Meru 5, safaris, Zanzibar, day trips, destinations zilizobaki, Booking Conditions / Terms / Privacy, makala za blog
4. Mteja: bei halisi, picha za Meru, social links, reviews halisi, SMTP ya email
5. Baadaye (zimeahirishwa): kurasa za DMC/B2B, tailor-made, accommodation, transport, mega-menu, filters, search, fomu ya quote

Ilisasishwa mwisho: 2026-12-10
