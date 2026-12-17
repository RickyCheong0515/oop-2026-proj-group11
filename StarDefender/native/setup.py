from pybind11.setup_helpers import Pybind11Extension
from setuptools import setup

setup(
    ext_modules=[Pybind11Extension("_sd_collision", ["collision.cpp"], cxx_std=17)],
    py_modules=[],
)
