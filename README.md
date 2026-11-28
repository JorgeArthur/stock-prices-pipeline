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