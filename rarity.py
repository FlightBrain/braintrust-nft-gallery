#!/usr/bin/env python3
"""Compute rarity scores + tiers for the collection.
Outputs public/rarity.json that the site consumes for card backs.
"""
import json
import pathlib
from character_builder import PEOPLE

OUT = pathlib.Path("public/rarity.json")

TRAIT_KEYS = ["hair_style", "hair_color", "eyes", "mouth", "beard", "shirt",
              "face_shape", "signature", "accessory", "brow_style", "skin"]

# Bonus weights for uniquely impactful traits
TRAIT_BONUS = {
    "accessory:laser_eyes":   25,
    "accessory:ar_glasses":   18,
    "signature:ai_agent":     22,
    "signature:bt_pin":       15,
    "signature:crown":        10,
    "signature:surfboard":    10,
    "signature:headset":      10,
    "signature:question_mark": 12,
    "signature:pint_glass":   10,
    "signature:cap":          8,
    "accessory:sunglasses":   8,
    "accessory:aviators":     10,
    "accessory:red_lips":     6,
    "accessory:glasses_clear": 7,
}


def count_traits(people):
    counts = {}
    for p in people:
        for k in TRAIT_KEYS:
            v = p.get(k, "none")
            counts[f"{k}:{v}"] = counts.get(f"{k}:{v}", 0) + 1
    return counts


def score_person(p, counts, total):
    score = 0.0
    breakdown = []
    for k in TRAIT_KEYS:
        v = p.get(k, "none")
        key = f"{k}:{v}"
        c = counts.get(key, 1)
        # Scarcity weight: 1/freq scaled
        weight = (total / c)
        score += weight
        breakdown.append({"trait": k.upper(), "value": str(v).upper(), "count": c, "weight": round(weight, 2)})
        # Bonus
        if key in TRAIT_BONUS:
            score += TRAIT_BONUS[key]
    return score, breakdown


def assign_tier(rank, total):
    """Heavy skew toward commons. Mythic 1, Legendary 2, Rare 2, Uncommon 3, Common 7 (total 15)."""
    if rank == 0:                      return "MYTHIC", "#FF3366"
    elif rank < 3:                     return "LEGENDARY", "#FFD93D"
    elif rank < 5:                     return "RARE", "#9D7AFF"
    elif rank < 8:                     return "UNCOMMON", "#00D9FF"
    else:                              return "COMMON", "#8B95A8"


def main():
    counts = count_traits(PEOPLE)
    total = len(PEOPLE)

    scored = []
    for p in PEOPLE:
        score, breakdown = score_person(p, counts, total)
        scored.append({
            "slug": p["slug"],
            "score": round(score, 2),
            "breakdown": breakdown,
        })

    # Sort descending by score, assign tier by rank
    scored.sort(key=lambda x: -x["score"])
    for rank, item in enumerate(scored):
        tier, color = assign_tier(rank, total)
        item["tier"] = tier
        item["tier_color"] = color
        item["rank"] = rank + 1

    # Re-key by slug
    by_slug = {item["slug"]: item for item in scored}
    OUT.write_text(json.dumps(by_slug, indent=2))
    print(f"Wrote {OUT}")
    print()
    print(f"{'RANK':<6}{'SLUG':<14}{'TIER':<14}{'SCORE':<8}")
    for item in scored:
        print(f"#{item['rank']:<5}{item['slug']:<14}{item['tier']:<14}{item['score']:<8}")


if __name__ == "__main__":
    main()
