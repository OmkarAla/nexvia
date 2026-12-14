"""Minimal DICOMweb + Orthanc client used by the worker and the seeder."""

from __future__ import annotations

from io import BytesIO

import httpx
import pydicom
from pydicom.dataset import Dataset


class OrthancClient:
    def __init__(
        self,
        base_url: str,
        user: str,
        password: str,
        client: httpx.Client | None = None,
        timeout: float = 20.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self._client = client or httpx.Client(timeout=timeout)
        self._auth = (user, password)

    def _get(self, path: str, **kwargs) -> httpx.Response:
        response = self._client.get(f"{self.base_url}{path}", auth=self._auth, **kwargs)
        response.raise_for_status()
        return response

    def stable_studies(self, since: int) -> tuple[list[str], int]:
        # Orthanc >= 26 uses the extended change type name "StableStudy";
        # the old "stable-studies" value is rejected with HTTP 400. Changes
        # carry Orthanc resource IDs, while DICOMweb needs StudyInstanceUID.
        response = self._get("/changes", params={"type": "StableStudy", "since": str(since)})
        payload = response.json()
        studies: list[str] = []
        for change in payload.get("Changes", []):
            if change.get("ChangeType") != "StableStudy":
                continue
            resource = self._get(f"/studies/{change['ID']}").json()
            uid = resource.get("MainDicomTags", {}).get("StudyInstanceUID")
            if uid:
                studies.append(uid)
        return sorted(set(studies)), int(payload.get("Last", since))

    def study_series(self, study_uid: str) -> list[dict]:
        response = self._get(f"/dicom-web/studies/{study_uid}/series")
        series = []
        for item in response.json():
            series.append(
                {
                    "series_uid": item.get("0020000E", {}).get("Value", [""])[0],
                    "modality": item.get("00080060", {}).get("Value", [""])[0],
                }
            )
        return series

    def series_instances(self, study_uid: str, series_uid: str) -> list[str]:
        response = self._get(f"/dicom-web/studies/{study_uid}/series/{series_uid}/instances")
        return [item.get("00080018", {}).get("Value", [""])[0] for item in response.json()]

    def download_instance(self, sop_instance_uid: str) -> Dataset:
        # DICOMweb returns DICOM SOP Instance UIDs, while Orthanc's
        # /instances/{id}/file endpoint expects the Orthanc resource ID.
        lookup = self._client.post(
            f"{self.base_url}/tools/find",
            json={"Level": "Instance", "Query": {"SOPInstanceUID": sop_instance_uid}},
            auth=self._auth,
        )
        lookup.raise_for_status()
        matches = lookup.json()
        if not matches:
            raise KeyError(f"instance not found: {sop_instance_uid}")
        response = self._get(f"/instances/{matches[0]}/file")
        return pydicom.dcmread(BytesIO(response.content))

    def upload_instance(self, payload: bytes) -> bool:
        response = self._client.post(
            f"{self.base_url}/instances",
            content=payload,
            headers={"Content-Type": "application/dicom"},
            auth=self._auth,
        )
        if response.status_code in (200, 201):
            return True
        if response.status_code == 409:
            return False
        response.raise_for_status()
        return False

    def find_studies(self, limit: int = 100) -> list[str]:
        response = self._get("/dicom-web/studies", params={"limit": limit})
        return [item.get("0020000D", {}).get("Value", [""])[0] for item in response.json()]

    def close(self) -> None:
        self._client.close()
