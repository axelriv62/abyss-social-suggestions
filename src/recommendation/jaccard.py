"""
This module contains the implementation of the Jaccard similarity metric.
"""

def jaccard_similarity(set1, set2):
    """Return the Jaccard similarity between two sets.

    The score is the size of the intersection divided by the size of the union.
    """
    # Compute the size of the common elements.
    intersection = len(set1.intersection(set2))
    # Compute the size of all unique elements.
    union = len(set1.union(set2))

    return intersection / union