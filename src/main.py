"""
Main entry point for the application.
This script initializes MongoDB schema and starts the real-time synchronization
between MongoDB and Neo4j in a background thread.
"""

from src import sync
from src.mongo.init import setup_mongodb_schema
from src.neo4j.utils import test_neo4j_connection

import sys
import time
import threading
import signal


def setup_signal_handlers(sync_thread):
    """
    Setup graceful shutdown on Ctrl+C.
    """
    def signal_handler(sig, frame):
        print("\n\n[MAIN] Shutting down gracefully...")
        print("[MAIN] Waiting for sync thread to finish...")
        # Give it a few seconds to finish
        sync_thread.join(timeout=5)
        print("[MAIN] Shutdown complete")
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)


def main():
    """
    Main application entry point.
    - Sets up MongoDB schema (creates collections, indexes, optionally seeds data)
    - Tests Neo4j connection
    - Starts sync process in background thread
    """
    # Step 1: Setup MongoDB Schema
    print("\n[MAIN] Step 1: Setting up MongoDB schema...")
    try:
        setup_mongodb_schema(seed_random_data_enabled=False) # Set to True if you want to reseed on every startup

        print("[MAIN] ✓ MongoDB schema ready")
    except Exception as e:
        print(f"[MAIN] ✗ MongoDB setup failed: {e}")
        sys.exit(1)

    # Step 2: Test Neo4j Connection
    print("\n[MAIN] Step 2: Testing Neo4j connection...")
    try:
        test_neo4j_connection()
        print("[MAIN] ✓ Neo4j connection successful")
    except Exception as e:
        print(f"[MAIN] ✗ Neo4j connection failed: {e}")
        print("[MAIN] Make sure Neo4j is running and credentials are correct in user_consts.py")
        sys.exit(1)

    # Step 3: Start Sync in Background Thread
    print("\n[MAIN] Step 3: Starting synchronization service...")
    sync_thread = threading.Thread(target=sync.main, daemon=False)

    # Setup signal handlers for graceful shutdown
    setup_signal_handlers(sync_thread)

    # Start the sync thread
    sync_thread.start()

    print("[MAIN] ✓ Synchronization service started in background")
    print("[MAIN] Press Ctrl+C to shutdown\n")

    # Keep main thread alive
    try:
        while sync_thread.is_alive():
            time.sleep(1)
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
