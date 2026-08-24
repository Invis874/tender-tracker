import sys
import requests
import os

def check_health():
    """Проверка здоровья приложения"""
    try:
        # Проверяем внутренний health endpoint
        response = requests.get(
            "http://localhost:8000/health",
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "ok":
                sys.exit(0)
        
        sys.exit(1)
        
    except Exception as e:
        print(f"Health check failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    check_health()