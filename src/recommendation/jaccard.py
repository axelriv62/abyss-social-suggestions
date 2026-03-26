"""
This module contains the implementation of the Jaccard similarity metric.
"""

def jaccard_similarity(set1, set2):
    """
    Return the Jaccard similarity between two sets.
    The score is the size of the intersection divided by the size of the union.
    :param: set1: First set of items (e.g., friends, groups, pages).
    :param: set2: Second set of items (e.g., friends, groups, pages).
    :return: Jaccard similarity score (float between 0 and 1).
    """
    # Compute the size of the common elements.
    intersection = len(set1.intersection(set2))
    # Compute the size of all unique elements.
    union = len(set1.union(set2))

    # Return 0 if both sets are empty (no common elements, no recommendation)
    if union == 0:
        return 0.0

    return intersection / union