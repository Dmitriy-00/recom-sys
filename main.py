"""Main entry point for the application."""

import uvicorn
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data.seed_data import seed_all_data


def main():
    """Run the application."""
    # Load seed data
    print("Loading example data...")
    seed_all_data()
    print("Data loaded!")

    # Run the server
    print("\nStarting server at http://localhost:8000")
    print("API documentation: http://localhost:8000/docs")
    print("\nPress Ctrl+C to stop\n")

    uvicorn.run(
        "recommender.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )


if __name__ == "__main__":
    main()
