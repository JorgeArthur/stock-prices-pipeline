# Database Architecture Decisions

### 1. Why four schemas?

We created four schemas to separate the responsibilities of the data pipeline:

- **Bronze:** Ingests and preserves raw API responses.
- **Silver:** Cleans, validates and structures the data.
- **Gold:** Exposes analytical outputs and business metrics.
- **Ops:** Monitors pipeline execution, failures, freshness and processing progress.

This separation improves maintainability and makes it easier to isolate problems within different pipeline stages.

### 2. Why preserve raw API responses?

Bronze stores the original API response alongside metadata identifying its source, symbol and retrieval time.

This allows us to reprocess the original data if transformation logic fails or changes, without necessarily requesting the API again.

### 3. Why JSONB?

JSONB accommodates changes in the API response structure. New JSON fields can be stored without modifying the Bronze table definition.

### 4. Why generate our own primary key?

The API does not provide a unique identifier for each retrieved response. We generate a surrogate key using PostgreSQL's identity column.

This gives every stored record a unique database identifier, independent of the source data.

### 5. Why NOT NULL constraints?

Mandatory columns enforce the presence of essential information, such as the pipeline execution ID, source, stock symbol, retrieval timestamp and API response.

These constraints protect basic data integrity at the database level, although additional validation is necessary to ensure the information is meaningful.

### 6. Why store metadata alongside the raw response?

Metadata columns make records easier to identify, filter and trace without querying the JSON document.

The response column preserves the original JSON payload, including fields that we may not currently extract into dedicated columns.

## Extraction Layer (`extract.py`)

**Purpose:** Retrieve daily stock market data from Alpha Vantage and return the raw response for downstream processing.

### Implementation

1. **Construct API parameters:** Define the endpoint, requested function (`TIME_SERIES_DAILY`), stock symbol, and API key.

2. **Establish HTTP request:** Use `requests.Session()` to send a GET request, with a 30-second timeout.

3. **Check HTTP status:** Use `response.raise_for_status()` to detect unsuccessful HTTP responses, such as server errors.

4. **Parse JSON response:** Convert the API response into a native Python dictionary using `response.json()`.

5. **Handle API-level errors:** Check for `Error Message`, `Note`, and `Information` keys to detect unsuccessful requests and API usage restrictions, including rate limits.

6. **Return raw data:** Return the dictionary using `return data`, preserving the original JSON structure and values for downstream processing and Bronze storage.

### Testing

- Successfully retrieved AAPL daily stock data.
- Confirmed the returned object was a Python dictionary.
- Inspected the metadata and daily price records.
- Verified that the response contained the expected fields, including open, high, low, close, and volume.

### Architectural decision

Extraction handles communication with the external API and basic response-level error detection. It does not clean, validate, or transform individual stock price records. Those responsibilities belong to subsequent pipeline stages.

## Stage 2. Transformation Layer

### Objective
Convert the raw Alpha Vantage API response into structured records with appropriate Python data types, ready for validation and database loading.

### Implementation
The `transform_daily()` function:

1. Extracts the stock symbol from the API metadata.
2. Iterates through the daily time series.
3. Converts trading dates from strings into Python `date` objects.
4. Converts OHLC prices from strings into `Decimal` objects.
5. Converts trading volume from strings into integers.
6. Creates one dictionary per trading date and appends it to a list.
7. Returns the complete list of transformed records.

### Architectural Decisions

- **Decimal instead of float:** financial prices require reliable decimal representation. Binary floating-point can introduce approximation errors.
- **Date instead of string:** dates should be represented as date objects so they can be handled consistently by Python and PostgreSQL.
- **One record per trading date:** the nested API response is flattened into a structure suitable for a relational table.
- **Transformation separated from extraction:** the extraction layer retrieves raw data. The transformation layer restruct