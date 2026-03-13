# GraphDB Importer API

A high-performance FastAPI service designed to batch-import graph data from flat files (CSV, Excel, Numbers) into a Neo4j database using a flexible, schema-driven approach.

## 🚀 Features

- **Multi-Format Support**: Automatically reads `.csv`, `.xlsx`, and `.numbers` files from a source folder.
- **Schema-Driven**: Define your nodes, edges, and properties in a simple `config.yml` file.
- **High Performance**: Uses Neo4j's `UNWIND` clause for bulk imports and vectorized pandas operations for data normalization.
- **Production-Ready Structure**: Modular FastAPI layout with clean separation of concerns.
- **Auto-Normalization**: Automatically cleans whitespace and lowercases identifier columns to prevent duplicate nodes.

## 📁 Project Structure

```text
app/
├── main.py                 # FastAPI application entry point
├── api/
│   ├── deps.py             # Shared dependencies (Neo4j, File Reader, Schema)
│   └── v1/
│       ├── api.py          # API Router aggregator
│       └── endpoints/
│           └── imports.py  # Graph import endpoint logic
├── core/
│   ├── config.py           # Pydantic settings (Environment Variables)
│   └── config.yml          # Graph structure configuration (Nodes/Edges)
├── db/
│   └── neo4j.py            # Neo4j repository and session management
├── schemas/
│   ├── graph.py            # Graph-related Pydantic models
│   └── import_results.py   # API response Pydantic models
├── services/
│   └── importer.py         # Core business logic (Bulk Importer service)
└── utils/
    └── file_reader.py      # File system and I/O utilities
```

## 🛠️ Setup & Installation

### 1. Prerequisites
- **Python 3.10+**
- **Neo4j Database** (Local or Neo4j Aura)
- [**uv**](https://github.com/astral-sh/uv) (Recommended) or `pip`

### 2. Configuration
Create a `.env` file in the root directory:

```env
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_secure_password
NEO4J_DATABASE=neo4j
INPUT_FOLDER_PATH=./data
```

### 3. Define Your Schema
Customize `app/core/config.yml` to match your data:

```yaml
nodes:
  - label: "Employee"
    id_property: "user_ad"
    properties: ["vn_fullname", "manager_user_ad"]
edges:
  - type: "REPORTS_TO"
    from_label: "Employee"
    from_id_col: "user_ad"
    to_label: "Employee"
    to_id_col: "manager_user_ad"
```

### 4. Install Dependencies
```bash
uv sync
```

## 🏃 Running the Application

### Start the Server
```bash
uv run uvicorn app.main:app --reload
```

### Trigger an Import
Place your data files in the `INPUT_FOLDER_PATH` and call the import endpoint:

- **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **CURL**:
  ```bash
  curl -X POST http://127.0.0.1:8000/api/v1/imports
  ```

