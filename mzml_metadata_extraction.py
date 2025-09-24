#!/usr/bin/env python3
"""
mzml_meta.py  – large-file friendly, optionally returns spectra & chromatograms
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional
import os
from lxml import etree
from rich.logging import RichHandler
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    datefmt="[%X]",
    handlers=[RichHandler()],
)
log = logging.getLogger("mzml_meta")

# ----------------------------------------------------------
NS = {"mz": "http://psi.hupo.org/ms/mzml"}
# ----------------------------------------------------------


def _cv_dict(elem: Optional[etree._Element]) -> Dict[str, str]:
    if elem is None:
        return {}
    return {
        p.get("name"): p.get("value", "")
        for p in elem.xpath(".//mz:cvParam | .//mz:userParam", namespaces=NS)
    }


def _list_of_dicts(tag: str, root: etree._Element) -> List[Dict[str, Any]]:
    return [
        dict(elem.attrib, **_cv_dict(elem))
        for elem in root.xpath(f".//mz:{tag}", namespaces=NS)
    ]


# ------------------------------------------------------------------
def extract_metadata(
    path: Path,
    include_spectra: bool = False,
    include_chromatograms: bool = False,
) -> Dict[str, Any]:
    """
    Extract header metadata only unless --spectra is True.
    When --spectra is True, also collect spectra and run-level metadata.
    Chromatograms are collected only when explicitly requested.
    """
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    header_root = etree.Element("temp_root")
    spectra: List[Dict[str, Any]] = []
    chromatograms: List[Dict[str, Any]] = []

    for event, elem in etree.iterparse(
        str(path), events=("end",), tag=f"{{{NS['mz']}}}*"
    ):
        local_tag = elem.tag.split("}")[-1]

        # header-level element
        if local_tag in {
            "cvList",
            "fileDescription",
            "referenceableParamGroupList",
            "sampleList",
            "instrumentConfigurationList",
            "softwareList",
            "dataProcessingList",
            "acquisitionSettingsList",
        }:
            header_root.append(elem)

        # optional spectra and run (only if --spectra requested)
        if include_spectra and local_tag == "spectrum":
            spectra.append(dict(elem.attrib, **_cv_dict(elem)))
            elem.clear()

        if include_chromatograms and local_tag == "chromatogram":
            chromatograms.append(dict(elem.attrib, **_cv_dict(elem)))
            elem.clear()

        # run element (only append if we are including spectra)
        if include_spectra and local_tag == "run":
            header_root.append(elem)

        # stop at </mzML>
        if local_tag == "mzML":
            break

    # ------------------------------------------------------------------
    meta = {
        "cvList": _list_of_dicts("cv", header_root),
        "fileDescription": {
            "fileContent": _cv_dict(header_root.find(".//mz:fileContent", NS)),
            "sourceFileList": _list_of_dicts("sourceFile", header_root),
            "contact": _list_of_dicts("contact", header_root),
        },
        "referenceableParamGroupList": _list_of_dicts(
            "referenceableParamGroup", header_root
        ),
        "sampleList": _list_of_dicts("sample", header_root),
        "instrumentConfigurationList": _list_of_dicts(
            "instrumentConfiguration", header_root
        ),
        "softwareList": _list_of_dicts("software", header_root),
        "dataProcessingList": [
            {
                **dp.attrib,
                "processingMethods": [
                    {**pm.attrib, **_cv_dict(pm)}
                    for pm in dp.xpath(".//mz:processingMethod", namespaces=NS)
                ],
            }
            for dp in header_root.xpath(".//mz:dataProcessing", namespaces=NS)
        ],
        "acquisitionSettingsList": _list_of_dicts(
            "acquisitionSettings", header_root
        ),
    }

    # run only if --spectra was supplied
    if include_spectra:
        meta["run"] = (
            dict(
                header_root.find(".//mz:run", NS).attrib,
                **_cv_dict(header_root.find(".//mz:run", NS)),
            )
            if header_root.find(".//mz:run", NS) is not None
            else {}
        )
        meta["spectrumList"] = spectra

    if include_chromatograms:
        meta["chromatogramList"] = chromatograms

    return meta


# -------------------- CLI --------------------
def main() -> None:
    parser = argparse.ArgumentParser(description="Extract mzML metadata")
    parser.add_argument("mzml_file", type=Path)
    parser.add_argument("--spectra", action="store_true", help="include spectra")
    parser.add_argument("--chromatograms", action="store_true", help="include chromatograms")
    args = parser.parse_args()

    meta = extract_metadata(
        args.mzml_file,
        include_spectra=args.spectra,
        include_chromatograms=args.chromatograms,
    )
    output_directory = "/home/mgeorge/testproject/meta_result"          # no trailing slash needed
    output_file_name = os.path.splitext(args.mzml_file)[0] + '_metadata.json'

    output_file_path = os.path.join(output_directory, output_file_name)
    with open( output_file_path , "w", encoding="utf-8") as f:
            for chunk in json.JSONEncoder(indent=2, ensure_ascii=False).iterencode(meta):
                f.write(chunk)
    json.dump(meta, sys.stdout, indent=2)
    log.info("Metadata extracted successfully.")


if __name__ == "__main__":
    main()
