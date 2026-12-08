# Minimal stand-in for the two gymnasium pieces the env uses (review only).
import numpy as _np
from . import spaces
class Env:
    def __init__(self, *a, **k): pass
    def reset(self, *, seed=None, options=None): pass
