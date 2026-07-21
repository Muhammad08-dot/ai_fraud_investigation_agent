import os
import json
import logging
from typing import List, Dict, Any, Optional

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("fraud_investigator_db")

# Global clients
db_client = None
is_firebase_active = False

def initialize_db():
    global db_client, is_firebase_active
    
    # Try initializing Firebase
    service_account_path = os.getenv("FIREBASE_SERVICE_ACCOUNT_KEY")
    if not service_account_path:
        # Check if local JSON file exists in current directory or backend directory
        for path in ["firebase-service-account.json", "backend/firebase-service-account.json"]:
            if os.path.exists(path):
                service_account_path = path
                break

    if service_account_path:
        try:
            import firebase_admin
            from firebase_admin import credentials, firestore
            
            # Check if already initialized
            if not firebase_admin._apps:
                if service_account_path.endswith(".json"):
                    cred = credentials.Certificate(service_account_path)
                else:
                    # Assume it is a raw JSON string
                    service_info = json.loads(service_account_path)
                    cred = credentials.Certificate(service_info)
                firebase_admin.initialize_app(cred)
                
            db_client = firestore.client()
            is_firebase_active = True
            logger.info("Firebase Firestore initialized successfully.")
            return
        except Exception as e:
            logger.error(f"Failed to initialize Firebase: {e}. Falling back to local JSON database.")
    else:
        logger.info("No Firebase service account key provided. Using local JSON database fallback.")

    # Fallback init
    fallback_path = get_fallback_path()
    if not os.path.exists(fallback_path):
        with open(fallback_path, "w") as f:
            json.dump([], f)
        logger.info(f"Created fallback JSON database at {fallback_path}")

def get_fallback_path() -> str:
    # Save database in backend/ folder, outside source directory app/
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, "db_fallback.json")

def save_investigation(report_data: Dict[str, Any]) -> bool:
    global db_client, is_firebase_active
    
    investigation_id = report_data.get("investigationId")
    if not investigation_id:
        logger.error("Missing investigationId in report data")
        return False
        
    if is_firebase_active and db_client:
        try:
            # Save to Firestore collection "investigations"
            db_client.collection("investigations").document(investigation_id).set(report_data)
            logger.info(f"Saved investigation {investigation_id} to Firestore.")
            return True
        except Exception as e:
            logger.error(f"Firestore save error: {e}. Trying fallback.")
            
    # Fallback write
    try:
        path = get_fallback_path()
        data = []
        if os.path.exists(path):
            with open(path, "r") as f:
                try:
                    data = json.load(f)
                except json.JSONDecodeError:
                    data = []
        
        # Upsert: remove existing if matches ID
        data = [item for item in data if item.get("investigationId") != investigation_id]
        data.append(report_data)
        
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
            
        logger.info(f"Saved investigation {investigation_id} to fallback JSON database.")
        return True
    except Exception as e:
        logger.error(f"Fallback save error: {e}")
        return False

def get_investigations() -> List[Dict[str, Any]]:
    global db_client, is_firebase_active
    
    if is_firebase_active and db_client:
        try:
            docs = db_client.collection("investigations").order_by("metadata.completedAt", direction="DESCENDING").stream()
            results = []
            for doc in docs:
                results.append(doc.to_dict())
            return results
        except Exception as e:
            logger.error(f"Firestore query error: {e}. Trying fallback.")
            
    # Fallback read
    try:
        path = get_fallback_path()
        if os.path.exists(path):
            with open(path, "r") as f:
                data = json.load(f)
                # Sort by completedAt descending
                data.sort(key=lambda x: x.get("metadata", {}).get("completedAt", ""), reverse=True)
                return data
    except Exception as e:
        logger.error(f"Fallback query error: {e}")
        
    return []

def get_investigation(investigation_id: str) -> Optional[Dict[str, Any]]:
    global db_client, is_firebase_active
    
    if is_firebase_active and db_client:
        try:
            doc_ref = db_client.collection("investigations").document(investigation_id)
            doc = doc_ref.get()
            if doc.exists:
                return doc.to_dict()
            return None
        except Exception as e:
            logger.error(f"Firestore get error: {e}. Trying fallback.")
            
    # Fallback read
    try:
        path = get_fallback_path()
        if os.path.exists(path):
            with open(path, "r") as f:
                data = json.load(f)
                for item in data:
                    if item.get("investigationId") == investigation_id:
                        return item
    except Exception as e:
        logger.error(f"Fallback get error: {e}")
        
    return None

# Auto-initialize on import
initialize_db()
