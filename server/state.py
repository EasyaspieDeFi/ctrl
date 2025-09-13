from dataclasses import dataclass, field
import os
from .paper_broker import PaperBroker

@dataclass
class Guard:
    armed: bool = False
    broker: PaperBroker = field(default_factory=PaperBroker)

def get_guard() -> Guard:
    global _GUARD
    try:
        return _GUARD
    except NameError:
        _GUARD = Guard(armed=(os.getenv('ARMED_DEFAULT','false').lower()=='true'))
        return _GUARD
