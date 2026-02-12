import os
import sqlite3
import shutil

DB_NAME = "hotel_automation.db"
UPLOAD_FOLDER = "uploads"


def full_reset():
    print("--- 🚨 FULL SYSTEM RESET 🚨 ---")

    # 1. Delete Database
    if os.path.exists(DB_NAME):
        try:
            os.remove(DB_NAME)
            print(f"✅ Deleted database: {DB_NAME}")
        except Exception as e:
            print(f"❌ Error deleting database: {e}")

    # 2. Clear Uploads Folder
    if os.path.exists(UPLOAD_FOLDER):
        try:
            for filename in os.listdir(UPLOAD_FOLDER):
                file_path = os.path.join(UPLOAD_FOLDER, filename)
                if os.path.isfile(file_path) or os.path.islink(file_path):
                    os.unlink(file_path)
                elif os.path.isdir(file_path):
                    shutil.rmtree(file_path)
            print(f"✅ Cleared uploads folder: {UPLOAD_FOLDER}")
        except Exception as e:
            print(f"❌ Error clearing uploads: {e}")

    # 3. Re-initialize DB
    print("\n--- Initializing Fresh Database ---")
    from init_db import init_db

    init_db()

    print("\n✨ System Reset Complete. Everything is clean.")


if __name__ == "__main__":
    full_reset()
