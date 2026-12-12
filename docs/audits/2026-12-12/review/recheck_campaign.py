"""Recompute scores and historical descriptive statistics from the frozen evidence.

This script does not train a model, modify a database, or extract ZIP members.
It checks a single exact archive and its listed internal SHA-256 hashes.
"""
import argparse
import csv
import hashlib
import io
import json
import math
import zipfile
from collections import Counter
from pathlib import Path

ARCHIVE = "rodada-avancada-20261212T123308Z.zip"
ARCHIVE_SHA = "712577866f0fd376d14f73d6fdb79bf908ac3b9e636ac578c0a67d6cc19e8fc7"
DATASET_SHA = "d963a69dad2c264ba30625b3aa042bb5522d06dfe1e71b8ad3f55dc0a225163a"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def run(path):
    require(sha(path.read_bytes()) == ARCHIVE_SHA, "Archive SHA-256 mismatch")
    root = Path(ARCHIVE).stem + "/"
    with zipfile.ZipFile(path) as z:
        require(z.testzip() is None, "ZIP CRC error")
        manifest = z.read(root + "SHA256SUMS.txt").decode().splitlines()
        require(len(manifest) == 35, "Wrong checksum count")
        for line in manifest:
            expected, name = line.split(maxsplit=1)
            require(sha(z.read(root + name.removeprefix("./"))) == expected,
                    "Internal hash mismatch: " + name)
        records = list(csv.DictReader(io.StringIO(z.read(root + "draws.csv").decode())))
        rows = [(int(r["contest"]), r["date"],
                 sorted(int(r[f"n{i}"]) for i in range(1, 7))) for r in records]
        require([r[0] for r in rows] == list(range(1, 3098)), "Invalid contests")
        require(all(len(set(r[2])) == 6 and all(1 <= k <= 60 for k in r[2])
                    for r in rows), "Invalid numbers")
        digest = sha(json.dumps(rows, ensure_ascii=False, separators=(",", ":")).encode())
        require(digest == DATASET_SHA, "Dataset SHA-256 mismatch")
        draws = {r[0]: set(r[2]) for r in rows}
        freq = Counter(n for values in draws.values() for n in values)
        overlaps = Counter(len(draws[i] & draws[i + 1]) for i in range(1, 3097))
        expected = len(rows) / 10
        x2 = math.fsum((freq[i] - expected) ** 2 / expected for i in range(1, 61))
        kprob = [(math.comb(6, i) * math.comb(54, 6 - i)) / math.comb(60, 6)
                 for i in range(7)]
        raw_overlap = math.fsum((overlaps[i] - 3096 * kprob[i]) ** 2 / (3096 * kprob[i])
                                for i in range(7))
        output = {"dataset_sha256": digest, "archive_sha256": ARCHIVE_SHA,
                  "internal_hashes": len(manifest), "contests": len(rows),
                  "frequency_10": freq[10], "frequency_26": freq[26], "pearson": x2,
                  "overlaps": [overlaps[i] for i in range(7)],
                  "overlap_pearson_unpooled": raw_overlap,
                  "pairs_with_at_least_5": [[i, i + 1] for i in range(1, 3097)
                                           if len(draws[i] & draws[i + 1]) >= 5],
                  "null_probability_any_overlap_ge5": -math.expm1(3096 * math.log1p(-sum(kprob[5:]))),
                  "score_recheck": {}}
        for filename in ("02-ml-all.json", "03-ml-cpu.json"):
            report = json.loads(z.read(root + filename))
            require(report["dataset_sha256"] == digest, "ML dataset mismatch")
            result = {}
            for name, model in report["models"].items():
                forecasts = model["forecasts"]
                require([f["contest"] for f in forecasts] == list(range(41, 3098)),
                        "Forecast targets mismatch")
                bs, ls, aa, cc = [], [], [], []
                for f in forecasts:
                    probabilities = f["probabilities"]
                    require(len(probabilities) == 60 and all(0 < p < 1 for p in probabilities),
                            "Invalid probabilities")
                    require(abs(math.fsum(probabilities) - 6) < 1e-9, "Marginal sum mismatch")
                    actual = draws[f["contest"]]
                    for n, p in enumerate(probabilities, 1):
                        y = int(n in actual)
                        bs.append((p - y) ** 2)
                        ls.append(-math.log(p) if y else -math.log1p(-p))
                        aa.append((p - .1) ** 2)
                        cc.append((p - .1) * (y - .1))
                b, l, a, c = (math.fsum(v) / len(v) for v in (bs, ls, aa, cc))
                errors = [abs(b - model["metrics"]["brier"]["mean"]),
                          abs(l - model["metrics"]["log_loss"]["mean"])]
                require(max(errors) < 1e-12, "Score mismatch: " + name)
                result[name] = {"contests": len(forecasts), "brier": b, "log_loss": l,
                                "absolute_errors": errors, "A": a, "C": c,
                                "calibration_slope_C_over_A": c / a if a > 1e-25 else None}
            output["score_recheck"][filename] = result
        return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    print(json.dumps(run(parser.parse_args().archive), indent=2, allow_nan=False))
