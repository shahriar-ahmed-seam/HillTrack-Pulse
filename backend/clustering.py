"""Spatial outbreak detection using DBSCAN.

Density-based clustering surfaces tight geographic groupings of cases that are
statistically unlikely to be coincidental — the signature of a local outbreak.
"""
from __future__ import annotations

import numpy as np
from sklearn.cluster import DBSCAN

from config import settings


def detect_clusters(patients: list[dict]) -> tuple[list[dict], bool]:
    """Annotate patients with ``cluster_id`` and flag clustered cases Critical.

    Returns the mutated patient list and whether any cluster was detected.
    """
    if not patients:
        return patients, False

    coords = np.array([[p["lat"], p["lng"]] for p in patients])
    labels = DBSCAN(
        eps=settings.DBSCAN_EPS,
        min_samples=settings.DBSCAN_MIN_SAMPLES,
    ).fit(coords).labels_

    cluster_found = False
    for patient, label in zip(patients, labels):
        patient["cluster_id"] = int(label)
        if label != -1:  # -1 == noise; anything else belongs to a cluster.
            patient["status"] = "Critical"
            cluster_found = True

    return patients, cluster_found
