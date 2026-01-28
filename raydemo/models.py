"""ML model serving using Ray Actors."""

import random
from typing import Any

import ray
from pydantic import BaseModel


class Prediction(BaseModel):
    input_id: str
    label: str
    confidence: float
    metadata: dict[str, Any] = {}


@ray.remote
class SentimentModel:
    def __init__(self, model_name: str = "sentiment-v1") -> None:
        self._model_name = model_name
        self._request_count = 0
        print(f"Loading model: {model_name}")

    def predict(self, text: str, input_id: str = "unknown") -> Prediction:
        self._request_count += 1
        return Prediction(
            input_id=input_id,
            label=random.choice(["positive", "negative", "neutral"]),
            confidence=random.uniform(0.6, 0.99),
            metadata={"model": self._model_name, "request_num": self._request_count},
        )

    def predict_batch(self, texts: list[tuple[str, str]]) -> list[Prediction]:
        return [self.predict(text, input_id) for input_id, text in texts]

    def get_stats(self) -> dict[str, Any]:
        return {"model_name": self._model_name, "total_requests": self._request_count}


class ModelPool:
    def __init__(self, num_replicas: int = 2) -> None:
        self._models = [SentimentModel.remote(f"sentiment-v1-replica-{i}") for i in range(num_replicas)]
        self._current = 0

    def predict(self, text: str, input_id: str = "unknown") -> Prediction:
        model = self._models[self._current]
        self._current = (self._current + 1) % len(self._models)
        return ray.get(model.predict.remote(text, input_id))  # type: ignore

    def get_all_stats(self) -> list[dict[str, Any]]:
        return ray.get([m.get_stats.remote() for m in self._models])  # type: ignore
