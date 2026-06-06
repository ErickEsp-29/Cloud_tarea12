import os
import random
from datetime import datetime, timezone

import requests
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL", "https://yxwwticwcrahxpknpqxg.supabase.co")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inl4d3d0aWN3Y3JhaHhwa25wcXhnIiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODA0NTQwNjksImV4cCI6MjA5NjAzMDA2OX0.q5JHqcc1PrDQ0Hod9y0wcgZMzTW-yslyrrRWETTf4TI")
TABLE_NAME = os.getenv("SUPABASE_TABLE", "users_measurements")


def compute_bmi(weight_kg: float, height_m: float) -> float:
    if height_m <= 0:
        raise ValueError("La altura debe ser mayor que 0")
    return round(weight_kg / (height_m * height_m), 2)


def bmi_category(value: float) -> str:
    if value < 18.5:
        return "Bajo peso"
    if value < 25:
        return "Normal"
    if value < 30:
        return "Sobrepeso"
    return "Obesidad"


payload = {
    "user_id": f"job_user_{random.randint(1000, 9999)}",
    "email": f"job_{random.randint(1000, 9999)}@demo.local",
    "weight_kg": round(random.uniform(55, 95), 2),
    "height_m": round(random.uniform(1.55, 1.95), 2),
    "image_path": "generated-by-databricks/job.png",
}

bmi_value = compute_bmi(payload["weight_kg"], payload["height_m"])
payload["bmi"] = bmi_value
payload["bmi_category"] = bmi_category(bmi_value)

headers = {
    "apikey": SUPABASE_ANON_KEY,
    "Authorization": f"Bearer {SUPABASE_ANON_KEY}",
    "Content-Type": "application/json",
    "Prefer": "return=representation",
}

response = requests.post(f"{SUPABASE_URL}/rest/v1/{TABLE_NAME}", headers=headers, json=payload, timeout=60)
response.raise_for_status()
print({"status": response.status_code, "inserted_at": datetime.now(timezone.utc).isoformat(), "payload": payload})
