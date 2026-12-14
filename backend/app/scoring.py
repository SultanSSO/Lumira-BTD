from .content import BIGFIVE_ITEMS, BIGFIVE_TRAITS, CLUSTERS, RIASEC_DIMENSIONS, RIASEC_ITEMS
from .models import TestSession


def valid_ids(kind: str) -> set[str]:
    if kind == "riasec":
        return {item["id"] for item in RIASEC_ITEMS}
    if kind == "bigfive":
        return {item["id"] for item in BIGFIVE_ITEMS}
    if kind == "clusters":
        return {cluster["slug"] for cluster in CLUSTERS}
    raise ValueError(f"Jenis tes tidak dikenal: {kind}")


def score_test(kind: str, answers: dict[str, int]) -> dict:
    if kind == "riasec":
        sums = {dim: 0 for dim in RIASEC_DIMENSIONS}
        for item in RIASEC_ITEMS:
            sums[item["dim"]] += int(answers[item["id"]])
        normalized = {dim: round((value - 6) / 24, 4) for dim, value in sums.items()}
        code = "".join(sorted(sums, key=lambda dim: sums[dim], reverse=True)[:3])
        return {"sums": sums, "normalized": normalized, "code": code}
    if kind == "bigfive":
        totals = {trait: 0 for trait in BIGFIVE_TRAITS}
        counts = {trait: 0 for trait in BIGFIVE_TRAITS}
        for item in BIGFIVE_ITEMS:
            totals[item["trait"]] += int(answers[item["id"]])
            counts[item["trait"]] += 1
        averages = {trait: round(totals[trait] / counts[trait], 4) for trait in BIGFIVE_TRAITS}
        normalized = {trait: round((value - 1) / 4, 4) for trait, value in averages.items()}
        return {"averages": averages, "normalized": normalized}
    if kind == "clusters":
        interests = {slug: int(value) for slug, value in answers.items()}
        return {
            "interests": interests,
            "top_clusters": sorted(interests, key=lambda slug: interests[slug], reverse=True)[:5],
        }
    raise ValueError(f"Jenis tes tidak dikenal: {kind}")
