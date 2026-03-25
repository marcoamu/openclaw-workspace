from fastapi import APIRouter

router = APIRouter()

@router.get("/api/system/stats")
def get_system_stats():
    import psutil
    return {
        "memory": round(psutil.virtual_memory().percent, 1),
        "disk": round(psutil.disk_usage("/").percent, 1),
        "cpu": round(psutil.cpu_percent(), 1),
        "temp": 45
    }
