from enum import Enum


class ProviderCode(str, Enum):
    EPAM_DIAL = "dial"
    OPENAI = "openai"
    AZURE = "azure"
    GOOGLE = "google"
    AWS_BEDROCK = "aws-bedrock"
