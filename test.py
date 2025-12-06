import gtsam
import numpy as np
from importlib.metadata import version

print("GTSAM module file:", gtsam.__file__)
print("GTSAM version:", version("gtsam"))
print("NumPy version:", np.__version__)
