#!/usr/bin/env python3
"""
Setup script for RetroShell - Zero Dependencies
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="retroshell",
    version="1.0.0",
    author="RetroShell Team", 
    description="A zero-dependency retro terminal UI library for Python",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: POSIX",
        "Operating System :: MacOS",
        "Operating System :: Microsoft :: Windows",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8", 
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Terminals",
        "Topic :: Text Processing :: General",
    ],
    python_requires=">=3.7",
    install_requires=[
        # Zero dependencies! All terminal control is built-in.
    ],
    keywords="terminal ui tui console ansi zero-dependency retro",
    project_urls={
        "Documentation": "https://github.com/retroshell/retroshell",
        "Source": "https://github.com/retroshell/retroshell",
        "Tracker": "https://github.com/retroshell/retroshell/issues",
    },
    entry_points={
        "console_scripts": [
            "retroshell-demo=retroshell.__main__:main",
        ],
    },
)