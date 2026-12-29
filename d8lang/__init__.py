"""d8lang: a dense language for AI agents, with English kept alongside."""
__version__ = "0.1.0"

from .codebook import DEFAULT, system_prompt  # noqa: E402,F401
from .codec import Envelope, encode_prompt, finish, plain, render  # noqa: E402,F401
from .memory import Item, block, format_item, parse_item  # noqa: E402,F401
