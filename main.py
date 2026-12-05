from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI()
Instrumentator().instrument(app).expose(app)


@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}


@app.get("/sonar-alert")
def trigger_sonar_alert(value: int):
    unused_variable = "este valor nunca se usa"  # Code smell S1481: variable local sin usar
    if value == value and value > 0:  # Code smell S1764: expresión idéntica a ambos lados
        return {"value": value}
    return {"value": 0}
    print("Código inalcanzable")  # Code smell S1763: código muerto después de return