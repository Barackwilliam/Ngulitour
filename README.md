# NGULI Treks & Safari Ltd – website

Website ya NGULI TREKS & SAFARI LTD (Moshi, Kilimanjaro), Destination Management Company ya Tanzania.
Django + Supabase (Postgres na Storage), inahostiwa Render, domain **www.ngulitours.com**.

## Kuanza (local)

```
pip install -r requirements.txt
cp env.example .env          # weka DJANGO_DEBUG=True
python manage.py migrate
python manage.py import_content      # tours, destinations, FAQ, kurasa na picha za gallery kutoka content/
python manage.py createsuperuser
python manage.py runserver
```

## Maudhui
- Kila kitu kinahaririwa kwenye `/admin/`: tours, bei, itinerary, destinations, FAQ, kurasa na gallery.
- Maudhui mapya kwa wingi: andika JSON kwa kufuata `content-prompts/README.md`, kisha
  `python manage.py import_content content/<faili>.json`.
- Anwani: `/kilimanjaro/`, `/tanzania-safaris/`, `/mount-meru/`, `/zanzibar/`, `/day-trips/`, `/cultural-tours/`,
  `/tours/`, `/tours/<tour>/`, `/destinations/<jina>/`, na kurasa za admin kwenye `/<slug>/` (mfano `/booking-conditions/`).

## Deploy (Render)
- Build command: `./build.sh` · Start command: `gunicorn config.wsgi`
- Environment: kila kitu kilicho kwenye `env.example`
- Baada ya deploy ya kwanza, kwenye Shell: `python manage.py import_content` na `python manage.py createsuperuser`
- Domain: Render → Settings → Custom Domains → ongeza `ngulitours.com` na `www.ngulitours.com`, kisha weka DNS records
  ambazo Render inaonyesha kwa msajili wa domain.

## Tests
```
python manage.py test tours
```
