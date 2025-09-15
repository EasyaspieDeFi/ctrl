import asyncio
import uvicorn
from server.api import app
# from controller.gamepad import poll_gamepad  # wire if you want one process

if __name__ == "__main__":
    # Run API (recommend a separate process/service in prod)
    uvicorn.run(app, host="127.0.0.1", port=8000)
