from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}


@app.get("/sonar-alert")
def trigger_sonar_alert(value: int):
    if value > 0:
        if value > 0:
            return {"value": value}
    return {"value": 0}

