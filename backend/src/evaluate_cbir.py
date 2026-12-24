"""Run with backend/venv/Scripts/python.exe backend/src/evaluate_cbir.py."""
import asyncio
import csv
import json
import math
import os
from pathlib import Path
from statistics import mean

from fastapi import UploadFile

HERE = Path(__file__).resolve().parent
OUTPUT = HERE.parent / "evaluation"
METHODS = {"color": "Color", "edge": "Edge", "hog": "HOG",
           "resnet": "ResNet-152", "fusion": "Fusion"}


def score(ranking, query, labels):
    """Return P@10 and AP after removing the query by identity, at any rank."""
    if len(ranking) != len(labels) or set(ranking) != set(labels):
        raise ValueError(f"Incomplete or duplicate ranking for {query}")
    others = [key for key in ranking if key != query]
    if len(others) < 10:
        raise ValueError("Precision@10 needs at least ten candidates")
    hits = [rank for rank, key in enumerate(others, 1) if labels[key] == labels[query]]
    precision = sum(rank <= 10 for rank in hits) / 10
    ap = sum(i / rank for i, rank in enumerate(hits, 1)) / len(hits) if hits else 0.0
    return precision, ap


async def main():
    os.chdir(HERE)  # The API looks up its feature cache relative to the working directory.
    import api

    if api.RES_model != "resnet152":
        raise ValueError("Expected the API to use ResNet-152")
    files = {f"/images/{cls}/{Path(path).name}": Path(path)
             for path, cls in api.db.data.itertuples(index=False, name=None)}
    labels = {key: path.parent.name for key, path in files.items()}
    # Older Edge caches contain NaNs from empty regions. Rebuild only those
    # descriptors in this process using the API's existing gallery extractor.
    edge = api.searchers["edge"]
    for sample in edge.samples:
        if not api.np.isfinite(sample["hist"]).all():
            key = f"/images/{sample['cls']}/{Path(sample['img']).name}"
            print(f"Recomputing invalid Edge descriptor: {key}")
            hist = edge.extractor.histogram(str(files[key]))
            sample["hist"] = hist / hist.sum() if hist.sum() else hist
    print(f"{len(files)} queries per method, distance = {api.d_type}")
    rows = []
    for method, name in METHODS.items():
        scores = []
        for query, path in files.items():
            with path.open("rb") as stream:
                upload = UploadFile(file=stream, filename=path.name)
                response = await api.search_image(method, upload, top_k=len(files))
            results = json.loads(response.body)["results"]
            if any(not math.isfinite(r["distance"]) or labels[r["img_path"]] != r["class"]
                   for r in results):
                raise ValueError(f"Invalid result for {method} on {query}")
            scores.append(score([r["img_path"] for r in results], query, labels))
            if len(scores) % 10 == 0:
                print(f"{name} {len(scores)}/{len(files)}", flush=True)
        rows.append((name, *map(mean, zip(*scores))))

    OUTPUT.mkdir(exist_ok=True)
    with (OUTPUT / "comparison.csv").open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(["Method", "Precision@10", "mAP"])
        print(f"{'Method':<14}{'Precision@10':>14}{'mAP':>12}")
        for name, precision, ap in rows:
            writer.writerow([name, precision, ap])
            print(f"{name:<14}{precision:14.6f}{ap:12.6f}")
    from cbir_chart import draw
    draw(rows, OUTPUT / "comparison.svg")


if __name__ == "__main__":
    asyncio.run(main())
