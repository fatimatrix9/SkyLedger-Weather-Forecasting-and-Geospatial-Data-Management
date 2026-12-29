<div align="center">

# SkyLedger
### Weather Forecasting and Geospatial Data Management Platform

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-REST%20API-009688?logo=fastapi&logoColor=white)
![Open--Meteo](https://img.shields.io/badge/Open--Meteo-Weather%20Data-0284C7)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-ORM-D71F00)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-Web%20Interface-F7DF1E?logo=javascript&logoColor=black)

</div>

**Project maintainer:** Fatima Ali  
**University:** Middlesex University Dubai  
**Degree:** BSc Artificial Intelligence and Data Science

## Project overview

SkyLedger is a full-stack weather data application that integrates forecast retrieval, geospatial location lookup, persistent data management and multi-format reporting. The platform provides a browser-based interface backed by a Python REST API, allowing users to explore current conditions, view short-term weather forecasts and manage stored weather requests.

The application retrieves forecast data from Open-Meteo, normalises the response and associates forecast records with geographic coordinates. SQLAlchemy ORM models organise locations, weather requests and individual daily snapshots in a relational database. The collected records can be exported in CSV, JSON and Markdown formats for further inspection or reporting.

The project demonstrates API integration, geospatial data handling, database design, input validation and structured data export. Forecasts are sourced from the external weather API; the application does not train or run its own weather prediction model.

## Key features

| Feature | Implementation |
| --- | --- |
| Current conditions | Retrieves temperature, observation time and weather code for a selected location |
| Five-day forecast | Displays daily maximum and minimum temperatures and precipitation totals |
| Search by place | Resolves a location name into coordinates using an external geocoding service |
| Coordinate-based lookup | Accepts latitude and longitude, with a coordinate-based label when reverse lookup is unsuccessful |
| Browser geolocation | Requests permission to obtain coordinates from the browser |
| Persistent requests | Records a selected location and date-range metadata, with associated forecast snapshots |
| Request management | Create, list, retrieve, update and delete saved requests through API endpoints |
| Data export | Downloads stored records as CSV, JSON or Markdown |
| Interactive interface | Provides forecast results, request controls, export options, loading states and error messages |
| API documentation | Exposes automatically generated interactive OpenAPI documentation |

## System architecture

```mermaid
flowchart TD
    U["User"] --> F["HTML / CSS / JavaScript interface"]
    F --> A["FastAPI REST API"]
    A --> V["Pydantic schemas and validation"]
    V --> G["Geocoding service"]
    V --> W["Weather service"]
    G --> GM["Open-Meteo geocoding API"]
    W --> WM["Open-Meteo forecast API"]
    G --> R["Request management"]
    W --> R
    R --> D["SQLAlchemy ORM"]
    D --> DB[("SQLite / PostgreSQL")]
    DB --> E["Export service"]
    E --> O["CSV / JSON / Markdown"]
    W --> F
    O --> F
```

The browser interface and API are served by the same application. The API validates incoming requests and calls asynchronous HTTP clients to retrieve external geocoding and forecast data. Where a user explicitly creates or updates a saved request, the backend stores location and forecast information in the database. The export service reads persisted records and serialises them into the requested format.

## Technology stack

| Layer | Technology | Purpose |
| --- | --- | --- |
| Backend | Python, FastAPI | REST endpoints and request processing |
| ASGI server | Uvicorn | Serves the backend and static application |
| Request validation | Pydantic | Typed inputs, data constraints and response schemas |
| External requests | HTTPX | Asynchronous communication with external APIs |
| Weather provider | Open-Meteo | Forecast and geocoding information |
| ORM | SQLAlchemy | Database models and relational queries |
| Local storage | SQLite | Persistent, file-based storage |
| Optional database | PostgreSQL, psycopg2 | External database connection through configuration |
| Browser client | HTML, CSS, JavaScript | Forms, forecast display and request controls |
| Location access | Browser Geolocation API | Permission-based coordinate retrieval |
| Testing | Python, HTTPX | Provided API smoke-test script |
| Deployment configuration | Railway, Procfile | Supplied build and startup configuration |

## Data processing workflow

### 1. Location resolution

The application accepts a place name or a latitude/longitude pair. The geocoding service requests the first matching place for a name search and extracts the place name, country, region and coordinates where available. Coordinate-based queries attempt a reverse lookup; if that fails, the API can retain a basic label containing the coordinates.

Coordinates are checked against valid latitude and longitude bounds. Location queries must provide a name or both coordinates.

### 2. Forecast retrieval and normalisation

The weather service calls the configured Open-Meteo forecast endpoint. The main route requests five forecast days and normalises provider data into a compact structure:

- Current temperature, timestamp and weather code.
- Date for each forecast day.
- Maximum daily temperature in degrees Celsius.
- Minimum daily temperature in degrees Celsius.
- Daily precipitation total in millimetres.

The response is rendered in the browser as a current-weather card and individual daily forecast cards. The source also contains service methods for additional current-weather variables and forecast fields, although they are not all displayed by the main interface.

### 3. Persistent weather requests

Users can create a saved request with geographic information and start/end date fields. The backend checks that the starting date does not come after the ending date and that the span does not exceed 14 days (15 calendar dates inclusive).

The saved record links to an existing or newly created location. The main create and update endpoints calculate a forecast length from the requested span and obtain forecast records. Each daily result can be stored with a date, maximum temperature, precipitation and the normalised daily JSON.

**Important implementation detail:** the supplied service sends the forecast length, but not the requested start and end dates, to the forecast provider. Saved dates are request metadata and are not proof that the returned snapshots correspond exactly to that range. This is not a historical weather archive or a date-specific backtesting tool.

### 4. Request management and exports

The backend provides CRUD endpoints for persisted weather requests. The update endpoint changes the location/date metadata and replaces associated snapshots with a new forecast response. The delete endpoint deletes snapshots before deleting their parent request.

The browser supports creating, listing, viewing and deleting requests; the update operation is available via the REST API.

Exports include all stored requests rather than only the latest displayed forecast:

- **CSV:** tabular request, location and snapshot data.
- **JSON:** structured request objects containing location and nested daily snapshot records.
- **Markdown:** human-readable formatted reporting.

## Database design

```mermaid
erDiagram
    LOCATIONS ||--o{ WEATHER_REQUESTS : has
    WEATHER_REQUESTS ||--o{ WEATHER_SNAPSHOTS : contains
    LOCATIONS {
        integer id PK
        string name
        string country
        string admin1
        float latitude
        float longitude
        datetime created_at
    }
    WEATHER_REQUESTS {
        integer id PK
        integer location_id FK
        datetime start_date
        datetime end_date
        datetime created_at
    }
    WEATHER_SNAPSHOTS {
        integer id PK
        integer request_id FK
        datetime observed_at
        float temp_c
        float precip_mm
        text raw_json
    }
```

| Table | Description |
| --- | --- |
| `locations` | Geographic records and coordinate information |
| `weather_requests` | Saved queries and selected date-range metadata |
| `weather_snapshots` | Daily forecast values associated with a saved request |

The default database is SQLite, with tables created during application initialisation. The database connection supports an alternative PostgreSQL URL through the `DATABASE_URL` environment variable.

## Repository structure

```text
.
├── README.md
├── DEPLOYMENT.md
├── .gitignore
├── requirements.txt
├── main.py
├── Procfile
├── railway.json
├── railway.toml
├── runtime.txt
├── start.sh
└── backend/
    ├── requirements.txt
    ├── app/
    │   ├── __init__.py
    │   ├── main.py
    │   ├── db.py
    │   ├── models.py
    │   ├── schemas.py
    │   ├── services/
    │   │   ├── __init__.py
    │   │   ├── geocode.py
    │   │   ├── weather.py
    │   │   └── export.py
    │   └── utils/
    │       ├── __init__.py
    │       └── validation.py
    ├── static/
    │   └── index.html
    └── tests/
        ├── __init__.py
        └── test_health.py
```

Configuration and documentation files are at the repository root. The backend package contains the API, business logic, database models, browser interface and tests. The root dependency file delegates to the existing backend requirements file so that installations from the root use the same dependencies.

## Local installation

Python 3.11 is the version specified in the included runtime configuration. Use an isolated Python environment.

Run the following from the repository root on macOS or Linux:

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

Open the following local addresses:

| Resource | URL |
| --- | --- |
| Weather dashboard | http://127.0.0.1:8000 |
| Interactive API documentation | http://127.0.0.1:8000/docs |
| Health check | http://127.0.0.1:8000/health |

Internet access is needed for real forecast and location queries. The implementation does not pass an API key to its configured weather provider. Provider access terms, quotas and availability should be checked separately before public or commercial deployment.

For a local database, leave `DATABASE_URL` unset. SQLite creates its database relative to the working directory. Do not commit generated database files, virtual environments or credentials.

## API reference

| Method | Endpoint | Function |
| --- | --- | --- |
| GET | `/` | Serve the web interface |
| GET | `/health` | Return service health |
| GET | `/info` | Return the supplied project metadata |
| GET | `/geocode/{name}` | Geocode a place name |
| GET | `/weather/current` | Retrieve current weather and five-day forecast |
| POST | `/weather/request` | Alternative create endpoint that fetches five forecast days |
| POST | `/requests` | Create a persistent weather request |
| GET | `/requests` | List saved requests |
| GET | `/requests/{request_id}` | Retrieve a request, location and snapshots |
| PUT | `/requests/{request_id}` | Update request parameters and replace snapshots |
| DELETE | `/requests/{request_id}` | Delete a saved request and its snapshots |
| GET | `/export?format=csv` | Export stored data in CSV |
| GET | `/export?format=json` | Export stored data in JSON |
| GET | `/export?format=md` | Export stored data in Markdown |

Use the interactive documentation to inspect request and response schemas.

### Example calls

Check the service status:

```bash
curl http://127.0.0.1:8000/health
```

Request a forecast by city name or coordinates:

```bash
curl "http://127.0.0.1:8000/weather/current?query=London"
curl "http://127.0.0.1:8000/weather/current?lat=51.5074&lon=-0.1278"
```

List and download saved records:

```bash
curl http://127.0.0.1:8000/requests
curl "http://127.0.0.1:8000/export?format=csv" -o weather_data.csv
curl "http://127.0.0.1:8000/export?format=json" -o weather_data.json
curl "http://127.0.0.1:8000/export?format=md" -o weather_data.md
```

When creating or updating a request through the API, provide `query` (or both `lat` and `lon`) and valid ISO-format `start_date` and `end_date` values.

## Application interface

The existing browser interface is implemented in [backend/static/index.html](backend/static/index.html). It includes:

- A location search and optional coordinate inputs.
- An on-demand current-weather and five-day forecast view.
- Permission-based device location access.
- Saved-request forms, lists and detail views.
- Download actions for all three export formats.
- Error states and loading indicators.

The application title and page heading have been updated to SkyLedger; the underlying layout and behaviour are retained. No screenshots were included in the uploaded project, so synthetic screenshots have not been added.

## Testing

The supplied smoke-test script checks the health, project information and forecast endpoints. Run it in a second terminal once the application is serving requests:

```bash
source venv/bin/activate
cd backend
python -m tests.test_health
```

The forecast test requires live external network access. For development, use the API schema to test missing parameters, invalid coordinate and date values, CRUD operations and data export.

Python syntax, browser JavaScript syntax, validation and mocked provider response processing have been checked in this packaging pass. Full server and database integration and live weather-provider calls have not been tested because the execution environment does not contain the complete dependencies or external provider connectivity.

## Deployment and configuration

Included files provide a Railway-oriented deployment setup, with the root entry point `main.py` and optional `PORT` environment variable. The root requirements file enables dependency installation from the repository root. The static directory is resolved relative to the API source rather than the working directory.

See the supplied [DEPLOYMENT.md](DEPLOYMENT.md) for configuration context. This does not establish that a deployment is active, and current hosting compatibility should be verified separately.

| Configuration | Purpose |
| --- | --- |
| `DATABASE_URL` | Optional external database connection string; otherwise uses local SQLite |
| `PORT` | Port used by the root deployment entry point |
| Python runtime | Python 3.11 specified in the runtime file |

## Limitations and future improvements

- Forecast accuracy, data availability and geocoding coverage depend on external providers.
- Selected dates currently describe saved-request metadata rather than controlling the exact forecast dates.
- Reverse geocoding may not resolve an address; coordinate labels remain usable.
- SQLite is intended for local development. PostgreSQL configuration is included but not verified in a deployed environment.
- The supplied backend lacks user accounts, per-user data isolation, production authentication and restrictive CORS.
- Browser geolocation requires permission and a secure browser context; avoid saving or exposing precise personal locations.
- Input handling and browser rendering should be hardened before public deployment.
- CSV export currently formats zero-valued measurements as empty cells; JSON preserves the values.
- No caching, historical weather retrieval, meteorological alerting or independently trained forecasting model is implemented.
- The original assessment-related project metadata remains in the supplied API information endpoint.

## Technical learning outcomes

SkyLedger demonstrates how a data-driven web application can connect external data sources to a REST backend, validate user input, perform location resolution, process forecast responses, persist structured observations, and export the resulting dataset for downstream analysis. The modular organisation separates API requests, services, validation, database models and presentation.
