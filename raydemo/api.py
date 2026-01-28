"""HTTP API using FastAPI."""

import ray
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Ray Data Platform")


class PredictRequest(BaseModel):
    text: str
    id: str = "unknown"


class PredictResponse(BaseModel):
    id: str
    label: str
    confidence: float
    metadata: dict


_model = None


def get_model():
    global _model
    if _model is None:
        from raydemo.models import SentimentModel
        ray.init(ignore_reinit_error=True)
        _model = SentimentModel.remote("api-sentiment-v1")
    return _model


@app.get("/health")
def health():
    return {"status": "healthy", "service": "ray-data-platform"}


@app.post("/predict")
def predict(req: PredictRequest) -> PredictResponse:
    model = get_model()
    prediction = ray.get(model.predict.remote(req.text, req.id))
    return PredictResponse(
        id=prediction.input_id,
        label=prediction.label,
        confidence=prediction.confidence,
        metadata=prediction.metadata,
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
