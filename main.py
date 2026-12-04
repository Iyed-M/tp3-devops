"""Task Management API: a minimal FastAPI application used for the DevOps labs With CI-CD."""

import socket
from typing import Dict, List, Optional

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="Task Management API")

# Allow the frontend (e.g. a Next.js dev server on another origin) to call this
# API directly from the browser. Tighten allow_origins to your frontend's exact
# origin(s) before deploying to production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------


class Operands(BaseModel):
    """Two numeric operands for the arithmetic endpoints."""

    a: float
    b: float


class Item(BaseModel):
    """An item stored in memory."""

    name: str
    description: Optional[str] = None


items: Dict[int, Item] = {
    1: Item(name="item1", description="first item"),
    2: Item(name="item2", description="second item"),
    3: Item(name="item3", description="third item"),
}

# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@app.get("/")
def root() -> dict:
    """Health check: confirms the application is running."""
    return {"message": "it works !"}


@app.get("/addition")
def addition(a: int, b: int) -> dict:
    """Return the sum of a and b."""
    return {"result a+b=": a + b, "developer": "Dev1"}


@app.get("/soustraction")
def soustraction(a: int, b: int) -> dict:
    """Return the difference a - b."""
    return {"result a-b=": a - b, "developer": "Dev1"}


def current_ip() -> str:
    """IP address of the network interface connected to the Internet."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("8.8.8.8", 80))
        return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        sock.close()


@app.get("/greeting")
def greeting(name: str) -> dict:
    """Greet the caller and report the host name and IP of the server."""
    return {
        "message": f"Hello, {name}",
        "developer": "Dev2",
        "hostname": socket.gethostname(),
        "IP": current_ip(),
    }


@app.post("/multiply")
def multiply(op: Operands) -> dict:
    """Return the product of the two operands."""
    return {"result a*b=": op.a * op.b, "developer": "Dev1"}


@app.post("/divide")
def divide(op: Operands) -> dict:
    """Return a / b, or HTTP 400 when b is zero."""
    if op.b == 0:
        raise HTTPException(status_code=400, detail="Division by zero")
    return {"result a/b=": op.a / op.b, "developer": "Dev2"}


@app.get("/items")
def list_items() -> List[dict]:
    """List every stored item with its id."""
    return [{"id": k, **v.model_dump()} for k, v in items.items()]


@app.delete("/remove/{item_id}")
def remove(item_id: int) -> dict:
    """Delete an item by id, or HTTP 404 when it does not exist."""
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Item not found")
    del items[item_id]
    return {"deleted": item_id, "developer": "Dev1"}


@app.get("/secure")
async def secure_endpoint(api_key: str = Header(...)) -> dict:
    """Protect access using a static API key passed in the api-key header."""
    if api_key != "mysecretkey":
        raise HTTPException(status_code=401, detail="Unauthorized")
    return {"message": "Welcome to the secure endpoint!"}
