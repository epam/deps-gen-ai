# flake8: noqa
# black: skip
# We need to patch LangChain to support Dial
import sys

# 1. If langchain_openai (or any of its submodules) is already loaded, remove it
for name in list(sys.modules):
    if name == "langchain_openai" or name.startswith("langchain_openai."):
        sys.modules.pop(name)

import aidial_integration_langchain.patch  # type: ignore

from .client import *

__all__ = client.__all__
