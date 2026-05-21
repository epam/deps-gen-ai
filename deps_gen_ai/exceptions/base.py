__all__ = ["BaseGenAIError", "NotFoundError", "InvalidProjectStructureError"]


class BaseGenAIError(Exception):
    code = "gen_ai_exception"


class NotFoundError(BaseGenAIError):
    code = "object_not_found"


class InvalidProjectStructureError(RuntimeError):
    code = "invalid_project_structure"
