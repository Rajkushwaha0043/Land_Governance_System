# Land Governance Portal

An Integrated GIS-based Digital Public Infrastructure for Land Governance.

## Quick start

    docker compose up -d db
    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py load_sample_parcels
    python manage.py runserver

Open http://127.0.0.1:8000

## GIS libraries

You need GDAL, GEOS, and PROJ on the host.

Ubuntu: `sudo apt install gdal-bin libgdal-dev libgeos-dev libproj-dev`
macOS:  `brew install gdal geos proj`

## Sample data

`python manage.py load_sample_parcels` inserts ~20 parcels around Maheru
(Hadbast 84), Tehsil Phagwara, Kapurthala, Punjab. All parcels are marked
`verification_status="DEMO"` — they are synthetic polygons, not official
cadastral boundaries. Replace them with real data from the Punjab Land
Records Department (Jamabandi) before treating them as authoritative.
