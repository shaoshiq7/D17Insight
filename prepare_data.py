"""Publish business tables, canonical semantics and metadata embeddings in PostgreSQL."""

import argparse
import json
from dotenv import load_dotenv
from src.services.semantic import prepare


def main():
    load_dotenv()
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config/semantic/sales.yaml")
    parser.add_argument("--root", default="data/research")
    parser.add_argument("--catalog-id", help="Published catalog ID (default from YAML)")
    args = parser.parse_args()
    doc = prepare(args.config, args.root, catalog_id=args.catalog_id)
    print(
        json.dumps(
            {
                "snapshot_id": doc["snapshot_id"],
                "business_schema": doc["business_schema"],
                "tables": doc["profiles"],
                "retrieval_documents": doc["document_count"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
