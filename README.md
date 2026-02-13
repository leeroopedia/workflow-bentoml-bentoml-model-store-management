# BentoML Model Store Management

> Save, version, export, and share ML model artifacts using BentoML's Model Store and cloud registry.

## Overview

### What is this?

A structured workflow for managing ML model artifacts throughout their lifecycle with [BentoML](https://github.com/bentoml/BentoML). It covers saving trained models into a local versioned store, loading them into serving services, organizing versions with labels and metadata, exporting/importing for portability, and syncing with BentoCloud for team collaboration.

### Why use this?

Managing ML model files manually — copying weights between machines, tracking which version is deployed, sharing models across a team — is error-prone and doesn't scale. BentoML's Model Store provides a structured, versioned repository that integrates directly with the serving and deployment pipeline. This workflow gives you ready-to-use scripts and modules for every step of that process.

### When to use this?

- You've trained a model and need to version it before serving
- You need to share model artifacts between development and production environments
- You want to organize models with labels and metadata for easy retrieval
- You need to export models as portable archives for CI/CD or cross-machine transfer
- Your team uses BentoCloud and needs push/pull workflows for model collaboration

**Example use cases:**
- Save a fine-tuned transformer model and serve it via BentoML
- Export a model archive to S3 for a deployment pipeline to pick up
- Pull a teammate's model from BentoCloud to reproduce their results locally
- Clean up old model versions to free disk space

---

## Quick Start

### Prerequisites

- Python 3.9+
- BentoML 1.4.0+

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-bentoml-bentoml-model-store-management.git
cd workflow-bentoml-bentoml-model-store-management
pip install -r requirements.txt
```

### Basic Usage

```bash
# Save a model directory to the store
python scripts/save_model.py ./my_trained_model/ --name my_model --label stage=dev

# List all models
python scripts/list_models.py

# Export a model as a portable archive
python scripts/export_model.py export my_model:latest ./exports/model.bentomodel

# Import it on another machine
python scripts/export_model.py import ./exports/model.bentomodel

# Delete a model version
python scripts/delete_model.py my_model:abc123 --yes
```

### Run the Full Lifecycle Example

```bash
# Demonstrates save → version → export → delete → import in one script
python examples/full_lifecycle.py
```

---

## Project Structure

```
workflow-bentoml-bentoml-model-store-management/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── default.yaml              # Configuration reference
├── src/
│   ├── __init__.py
│   ├── store/                     # Save and delete models
│   │   ├── __init__.py
│   │   ├── save.py                # bentoml.models.create() wrappers
│   │   └── cleanup.py            # Model deletion utilities
│   ├── loaders/                   # Load models into services
│   │   ├── __init__.py
│   │   ├── bentoml_loader.py     # BentoModel (local store)
│   │   └── huggingface_loader.py # HuggingFaceModel (HF Hub)
│   ├── versioning/                # List, inspect, filter models
│   │   ├── __init__.py
│   │   └── listing.py            # Version queries and label filtering
│   └── transfer/                  # Export, import, push, pull
│       ├── __init__.py
│       ├── export_import.py      # Local/remote export and import
│       └── cloud_sync.py         # BentoCloud push/pull
├── scripts/                       # CLI entry points
│   ├── save_model.py             # Save model artifacts
│   ├── list_models.py            # List and inspect models
│   ├── export_model.py           # Export/import archives
│   ├── sync_cloud.py             # Push/pull to BentoCloud
│   └── delete_model.py           # Remove model versions
├── examples/                      # Runnable examples
│   ├── save_and_serve.py         # Train → save → serve
│   ├── huggingface_model.py      # HuggingFace model service
│   └── full_lifecycle.py         # Complete lifecycle demo
└── tests/
    ├── __init__.py
    ├── test_store.py             # Save/delete tests
    └── test_versioning.py        # Listing/filtering tests
```

**Why this structure?** The workflow covers four distinct concerns — storing, loading, versioning, and transferring models — so the `src/` directory groups code by responsibility. The `scripts/` directory provides standalone CLI tools for each operation, while `examples/` shows how the pieces fit together in real scenarios.

---

## Configuration

BentoML uses environment variables and a configuration file at `~/.bentoml/configuration.yaml`. The `config/default.yaml` in this repo documents the relevant settings.

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `BENTOML_HOME` | Root directory for BentoML artifacts | `~/bentoml` |
| `BENTO_CLOUD_API_KEY` | API key for BentoCloud authentication | (none) |
| `BENTOML_HF_CACHE_DIR` | Cache directory for HuggingFace models | (system default) |

---

## Detailed Usage

### Step 1: Save a Model

Save model files from a directory or single file into the versioned store:

```python
import bentoml
import shutil
from pathlib import Path

with bentoml.models.create(
    "my_model",
    labels={"framework": "pytorch", "stage": "production"},
    metadata={"accuracy": 0.95, "epochs": 10},
) as model_ref:
    # Copy your model files into model_ref.path
    shutil.copy2("model.pt", Path(model_ref.path) / "model.pt")

print(model_ref.tag)  # my_model:<auto-version>
```

Or use the script:

```bash
python scripts/save_model.py ./model_dir/ --name my_model --label stage=prod
```

### Step 2: Load a Model in a Service

Declare models as class attributes so BentoML tracks them as dependencies:

```python
import bentoml
from _bentoml_sdk.models import BentoModel

@bentoml.service
class MyService:
    model_ref = BentoModel("my_model:latest")

    def __init__(self):
        import torch
        self.model = torch.load(Path(self.model_ref.path) / "model.pt")

    @bentoml.api
    def predict(self, data: list[float]) -> float:
        return self.model(data)
```

For HuggingFace models:

```python
from _bentoml_sdk.models import HuggingFaceModel

@bentoml.service
class TextService:
    model_ref = HuggingFaceModel("google-bert/bert-base-uncased")
```

### Step 3: Version and Organize

```bash
# List all models
python scripts/list_models.py

# List versions of a specific model
python scripts/list_models.py --name my_model

# Get detailed info
python scripts/list_models.py --tag my_model:latest --output json

# Filter by label
python scripts/list_models.py --label stage=production
```

### Step 4: Export and Import

```bash
# Export to a local file
python scripts/export_model.py export my_model:latest ./model.bentomodel

# Export to S3
python scripts/export_model.py export my_model:latest s3://bucket/models/model.bentomodel

# Import from a file
python scripts/export_model.py import ./model.bentomodel
```

### Step 5: Sync with BentoCloud

```bash
# Authenticate first
bentoml cloud login --api-token <your-token>

# Push a model
python scripts/sync_cloud.py push my_model:latest

# Pull a model
python scripts/sync_cloud.py pull my_model:abc123
```

### Step 6: Clean Up

```bash
# Delete a specific version
python scripts/delete_model.py my_model:abc123 --yes

# Delete all versions of a model
python scripts/delete_model.py my_model --all-versions --yes
```

---

## Development

### Running Tests

```bash
pip install pytest
pytest tests/ -v
```

### Code Style

This project follows standard Python conventions with type hints on all function signatures. Logging uses the `logging` module at INFO level for progress and DEBUG for details.

---

## References

- [BentoML GitHub Repository](https://github.com/bentoml/BentoML)
- [BentoML Documentation](https://docs.bentoml.com)
- [Model Loading and Management Guide](https://docs.bentoml.com/en/latest/build-with-bentoml/model-loading-and-management.html)
- [BentoCloud Documentation](https://docs.bentoml.com/en/latest/bentocloud/how-tos/manage-models.html)

---

## License

This project is provided under the [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0).
