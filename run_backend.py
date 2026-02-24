"""ClinicFlow AI - Backend Server Launcher"""

import uvicorn
from backend.config import BACKEND_HOST, BACKEND_PORT

if __name__ == "__main__":
    uvicorn.run(
        "backend.api:app",
        host=BACKEND_HOST,
        port=BACKEND_PORT,
        reload=True,
    )
