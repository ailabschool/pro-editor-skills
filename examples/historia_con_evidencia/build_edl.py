#!/usr/bin/env python3
"""Arma los seis EDL (tres piezas, 16:9 y 9:16). Para una sola: python3 monta.py turco 9:16 1080"""
import os, subprocess, sys
A = os.path.dirname(os.path.abspath(__file__))
for k in ("turco", "eliza", "pixel"):
    for f in ("16:9", "9:16"): subprocess.run([sys.executable, os.path.join(A, "monta.py"), k, f, "720"], check=True)
