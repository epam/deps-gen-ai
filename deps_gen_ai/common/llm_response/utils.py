import math

from langchain_core.messages import AIMessage

__all__ = ["langchain_confidence_from_response"]


def langchain_confidence_from_response(response: AIMessage) -> float | None:
    if (logprobs_data := response.response_metadata.get("logprobs")) is not None:
        logprobs = [token_meta["logprob"] for token_meta in logprobs_data["content"]]
        return math.exp(float(sum(logprobs) / len(logprobs)))

    return None
