import json
from pathlib import Path

import pandas as pd

from config.olap_catalog import (
    DIMENSIONS,
    HIERARCHIES,
)

from services.olap_live_service import (
    get_dimension_members,
    get_hierarchy_level,
    get_hierarchy_children,
)


BASE_DIR = Path(__file__).resolve().parents[1]
SNAPSHOT_DIR = BASE_DIR / "snapshot"

MEASURE_KEYS = ["credit_count"]

EXPECTED_LEVEL_COUNTS = {
    "age": [1, 2, 5, 53],
    "duration": [1, 3, 5],
    "purpose": [1, 5, 10],
}

HIERARCHY_COLUMNS = {
    "age": [
        None,
        "age_group",
        "age",
        "age_exact",
    ],
    "duration": [
        None,
        "duration",
        "duration_band",
    ],
    "purpose": [
        None,
        "purpose",
        "purpose_detail",
    ],
}


# ==================================================
# 1. Chargement du Snapshot
# ==================================================

def load_snapshot():

    df = pd.read_csv(
        SNAPSHOT_DIR / "cube_data.csv",
        dtype=str,
        keep_default_na=False,
        encoding="utf-8",
    )

    assert df.shape == (1000, 39)

    return df


# ==================================================
# 2. Export des membres des attributs
# ==================================================

def export_members(snapshot):

    result = {}

    print("\nEXPORT DES ATTRIBUTS OLAP")
    print("-" * 70)

    for key, dimension in DIMENSIONS.items():

        members = get_dimension_members(key)

        assert members, (
            f"Aucun membre pour {key}"
        )

        assert len(set(members.values())) == len(members)

        snapshot_values = set(
            snapshot[key].astype(str)
        )

        ssas_values = set(members.keys())

        assert snapshot_values == ssas_values, (
            f"Difference de membres pour {key}: "
            f"Snapshot={snapshot_values}, "
            f"SSAS={ssas_values}"
        )

        result[key] = {
            "label": dimension["label"],
            "hierarchy": dimension["hierarchy"],
            "level": dimension["level"],
            "members": [
                {
                    "caption": caption,
                    "unique_name": unique_name,
                    "order": order,
                }
                for order, (caption, unique_name)
                in enumerate(members.items())
            ],
        }

        print(
            f"{key:20s} : "
            f"{len(members):3d} membres - SUCCES"
        )

    assert len(result) == 17

    return result


# ==================================================
# 3. Export des niveaux hierarchiques
# ==================================================

def export_hierarchy_levels(
    hierarchy_key,
    snapshot,
):

    hierarchy = HIERARCHIES[hierarchy_key]

    levels = []

    for level_index, level in enumerate(
        hierarchy["levels"]
    ):

        df = get_hierarchy_level(
            hierarchy_key,
            level_index,
            MEASURE_KEYS,
        )

        expected_count = EXPECTED_LEVEL_COUNTS[
            hierarchy_key
        ][level_index]

        assert len(df) == expected_count

        assert df["credit_count"].sum() == 1000

        assert df["member_unique_name"].is_unique

        snapshot_column = HIERARCHY_COLUMNS[
            hierarchy_key
        ][level_index]

        members = []

        for order, (_, row) in enumerate(
            df.iterrows()
        ):

            caption = str(row["member_caption"])

            unique_name = str(
                row["member_unique_name"]
            )

            credit_count = int(
                row["credit_count"]
            )

            if snapshot_column is None:

                snapshot_count = len(snapshot)

            else:

                snapshot_count = int(
                    snapshot[snapshot_column]
                    .eq(caption)
                    .sum()
                )

            assert snapshot_count == credit_count, (
                f"Effectif incorrect : "
                f"{hierarchy_key} / {caption}"
            )

            members.append({
                "caption": caption,
                "unique_name": unique_name,
                "order": order,
                "credit_count": credit_count,
                "parent": None,
                "children": [],
            })

        levels.append({
            "level_index": level_index,
            "label": level["label"],
            "mdx": level["mdx"],
            "snapshot_column": snapshot_column,
            "members": members,
        })

        print(
            f"  Niveau {level_index} : "
            f"{len(members)} membres - SUCCES"
        )

    return levels


# ==================================================
# 4. Export des relations parent-enfant
# ==================================================

def export_relationships(
    hierarchy_key,
    levels,
    snapshot,
):

    relation_count = 0

    for level_index in range(len(levels) - 1):

        current_level = levels[level_index]
        next_level = levels[level_index + 1]

        next_members = {
            member["unique_name"]: member
            for member in next_level["members"]
        }

        for parent in current_level["members"]:

            children_df = get_hierarchy_children(
                hierarchy_key,
                parent["unique_name"],
                MEASURE_KEYS,
            )

            assert not children_df.empty

            assert (
                children_df["credit_count"].sum()
                == parent["credit_count"]
            )

            for _, row in children_df.iterrows():

                child_name = str(
                    row["member_unique_name"]
                )

                assert child_name in next_members

                child = next_members[child_name]

                assert child["parent"] is None

                assert child["caption"] == str(
                    row["member_caption"]
                )

                assert child["credit_count"] == int(
                    row["credit_count"]
                )

                # Verification dans le Snapshot

                child_column = next_level[
                    "snapshot_column"
                ]

                mask = snapshot[child_column].eq(
                    child["caption"]
                )

                parent_column = current_level[
                    "snapshot_column"
                ]

                if parent_column is not None:

                    mask &= snapshot[parent_column].eq(
                        parent["caption"]
                    )

                assert int(mask.sum()) == (
                    child["credit_count"]
                )

                # Enregistrement de la relation

                child["parent"] = (
                    parent["unique_name"]
                )

                parent["children"].append(
                    child_name
                )

                relation_count += 1

        assert all(
            member["parent"] is not None
            for member in next_level["members"]
        )

    return relation_count


# ==================================================
# 5. Export des trois hierarchies
# ==================================================

def export_hierarchies(snapshot):

    result = {}

    print("\nEXPORT DES HIERARCHIES")
    print("-" * 70)

    for key, hierarchy in HIERARCHIES.items():

        print(f"\n{hierarchy['label']}")

        levels = export_hierarchy_levels(
            key,
            snapshot,
        )

        relation_count = export_relationships(
            key,
            levels,
            snapshot,
        )

        member_count = sum(
            len(level["members"])
            for level in levels
        )

        assert relation_count == member_count - 1

        result[key] = {
            "label": hierarchy["label"],
            "mdx": hierarchy["mdx"],
            "member_count": member_count,
            "relation_count": relation_count,
            "levels": levels,
        }

        print(
            f"  Total : {member_count} membres, "
            f"{relation_count} relations - SUCCES"
        )

    assert len(result) == 3

    return result


# ==================================================
# 6. Enregistrement JSON
# ==================================================

def save_json(filename, data):

    path = SNAPSHOT_DIR / filename

    path.write_text(
        json.dumps(
            data,
            indent=4,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    print(
        f"{filename} : "
        f"{path.stat().st_size / 1024:.2f} Ko"
    )


# ==================================================
# 7. Execution principale
# ==================================================

def main():

    print("=" * 70)
    print("EXPORT DES METADONNEES OLAP")
    print("=" * 70)

    snapshot = load_snapshot()

    members = export_members(snapshot)

    hierarchies = export_hierarchies(snapshot)

    attribute_member_count = sum(
        len(item["members"])
        for item in members.values()
    )

    hierarchy_member_count = sum(
        item["member_count"]
        for item in hierarchies.values()
    )

    relation_count = sum(
        item["relation_count"]
        for item in hierarchies.values()
    )

    assert hierarchy_member_count == 86
    assert relation_count == 83

    print("\nRESUME")
    print("-" * 70)

    print(f"Attributs OLAP : {len(members)}")
    print(f"Membres des attributs : {attribute_member_count}")
    print(f"Hierarchies : {len(hierarchies)}")
    print(f"Membres hierarchiques : {hierarchy_member_count}")
    print(f"Relations parent-enfant : {relation_count}")

    print("\nFICHIERS GENERES")
    print("-" * 70)

    save_json("members.json", members)
    save_json("hierarchies.json", hierarchies)

    print("\n" + "=" * 70)
    print("EXPORT DES METADONNEES TERMINE AVEC SUCCES")
    print("=" * 70)


if __name__ == "__main__":
    main()