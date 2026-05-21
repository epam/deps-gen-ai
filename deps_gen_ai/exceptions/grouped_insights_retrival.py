from .base import BaseGenAIError

__all__ = ["GroupedInsightsRetrievalError", "GroupedInsightsRetrievalArrayError"]


class GroupedInsightsRetrievalError(BaseGenAIError):
    pass


class GroupedInsightsRetrievalArrayError(GroupedInsightsRetrievalError):
    pass
