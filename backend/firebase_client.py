import logging
import os

logger = logging.getLogger(__name__)

db = None
is_connected = False

def init_firebase():
    global db, is_connected
    key_path = os.path.join(os.path.dirname(__file__), "serviceAccountKey.json")
    
    if not os.path.exists(key_path):
        logger.warning(
            "serviceAccountKey.json not found. Firebase will be disabled. "
            "App will run in mock-only mode."
        )
        return

    try:
        import firebase_admin
        from firebase_admin import credentials, firestore

        if not firebase_admin._apps:
            cred = credentials.Certificate(key_path)
            firebase_admin.initialize_app(cred)

        db = firestore.client()
        is_connected = True
        logger.info("Firebase Firestore connected successfully!")
    except Exception as e:
        logger.error(f"Failed to connect to Firebase: {e}")

def get_db():
    return db

def get_status():
    return is_connected
