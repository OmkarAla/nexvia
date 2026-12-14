"""Replace synthetic CR demo studies with held-out NIH ChestX-ray14 samples.

The NIH sample is CC0-1.0. Only six de-identified test-patient images are
written into data/demo; the 1.8 GB source sample stays under data/nih/ (ignored).
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from imaging_platform.data.make_dicom import (  # noqa: E402
    CR_IMAGE_STORAGE,
    _base_dataset,
    _write_series,
)

# Held-out test-patient images from the official NIH sample (seed 7 split).
SELECTED = [
    ("00000545_000.png", "Effusion|Infiltration"),
    ("00001437_042.png", "Atelectasis|Infiltration"),
    ("00001373_002.png", "Cardiomegaly|Infiltration"),
    ("00000556_000.png", "Nodule"),
    ("00000103_001.png", "Mass|Pneumothorax"),
    ("00002533_003.png", "Edema"),
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Import held-out NIH CR studies")
    parser.add_argument("--source", default="data/nih/sample")
    parser.add_argument("--out", default="data/demo")
    parser.add_argument("--size", type=int, default=512)
    args = parser.parse_args()

    source = Path(args.source)
    out = Path(args.out)
    labels = pd.read_csv(source / "sample_labels.csv").set_index("Image Index")
    images_dir = source / "images"

    cr_root = out / "cr"
    if cr_root.exists():
        shutil.rmtree(cr_root)
    cr_root.mkdir(parents=True)

    studies = []
    for index, (image_name, findings) in enumerate(SELECTED):
        row = labels.loc[image_name]
        report = findings.replace("_", " ").replace("|", " + ")
        dataset = _base_dataset(
            study_key=f"nih-cr-{index}",
            series_key=f"nih-cr-series-{index}",
            instance_key=f"nih-cr-instance-{index}",
            sop_class=CR_IMAGE_STORAGE,
            modality="CR",
            description=f"NIH ChestX-ray14 - {report}",
            series_number=1,
            instance_number=1,
        )
        dataset.PatientName = "ANON^NIH"
        dataset.PatientID = f"NIHSAMPLE-{index:02d}"
        dataset.PatientBirthDate = ""
        dataset.PatientSex = "O"
        dataset.AccessionNumber = "NIH-SAMPLE"
        dataset.StudyID = "NIH-SAMPLE"
        dataset.Manufacturer = "NIH ChestX-ray14"
        dataset.InstitutionName = "NIH Clinical Center (public sample)"
        dataset.BodyPartExamined = "CHEST"
        dataset.ViewPosition = str(row.get("View Position", ""))
        dataset.Rows = args.size
        dataset.Columns = args.size
        dataset.SamplesPerPixel = 1
        dataset.PhotometricInterpretation = "MONOCHROME2"
        dataset.BitsAllocated = 8
        dataset.BitsStored = 8
        dataset.HighBit = 7
        dataset.PixelRepresentation = 0
        dataset.PixelSpacing = [0.14, 0.14]

        image = Image.open(images_dir / image_name).convert("L")
        image = image.resize((args.size, args.size), Image.Resampling.LANCZOS)
        dataset.PixelData = np.asarray(image, dtype=np.uint8).tobytes()

        relative = Path("cr") / f"study-{index:02d}"
        _write_series(out / relative, [dataset])
        studies.append(
            {
                "study_uid": str(dataset.StudyInstanceUID),
                "modality": "CR",
                "description": str(dataset.StudyDescription),
                "n_instances": 1,
                "path": str(relative).replace("\\", "/"),
                "source": "NIH ChestX-ray14 sample (CC0-1.0), held-out test patient",
            }
        )

    ct_dir = out / "ct"
    if ct_dir.exists():
        shutil.rmtree(ct_dir)

    manifest = {
        "synthetic": False,
        "source": "NIH ChestX-ray14 sample (CC0-1.0), held-out test patients",
        "studies": studies,
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"wrote {len(studies)} real NIH CR studies to {out}")


if __name__ == "__main__":
    main()
