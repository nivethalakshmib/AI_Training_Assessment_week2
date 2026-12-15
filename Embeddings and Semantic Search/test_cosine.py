"""Sanity checks for the hand-written cosine_similarity (run: python test_cosine.py)."""
import numpy as np
from semantic_search import cosine_similarity

assert abs(cosine_similarity([1, 0], [1, 0]) - 1.0) < 1e-9      # identical direction
assert abs(cosine_similarity([1, 0], [0, 1])) < 1e-9            # orthogonal
assert abs(cosine_similarity([1, 2], [-1, -2]) + 1.0) < 1e-9    # opposite
assert abs(cosine_similarity([2, 4], [1, 2]) - 1.0) < 1e-9      # scale-invariant
assert cosine_similarity([0, 0], [1, 1]) == 0.0                 # zero vector is safe
a, b = np.random.default_rng(0).normal(size=(2, 50))
ref = (a @ b) / (np.linalg.norm(a) * np.linalg.norm(b))
assert abs(cosine_similarity(a, b) - ref) < 1e-12
print("cosine_similarity: all 6 checks passed")
