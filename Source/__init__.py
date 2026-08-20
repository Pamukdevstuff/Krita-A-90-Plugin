from .a90_jumpscare import A90Extension
from krita import Krita

Krita.instance().addExtension(A90Extension(Krita.instance()))
