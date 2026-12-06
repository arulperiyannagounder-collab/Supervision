"""Tests for the FastAPI backend endpoints."""

from __future__ import annotations

import io
from PIL import Image
from fastapi.testclient import TestClient

from api.main import create_app


def test_health_and_tasks_endpoints(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("AUTOSIGHT_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("NVIDIA_API_KEY", "")
    app = create_app()
    client = TestClient(app)

    health = client.get("/api/health")
    assert health.status_code == 200
    data = health.json()
    assert data["status"] == "ok"
    assert data["nvidia_configured"] is False
    assert data["total_tasks"] == 0

    gen = client.post(
        "/api/tasks/generate",
        json={"count": 3, "normal_ratio": 0.34, "base_seed": 42},
    )
    assert gen.status_code == 200
    gen_data = gen.json()
    assert gen_data["generated_count"] == 3
    task_id = gen_data["tasks"][0]["task_id"]

    listed = client.get("/api/tasks")
    assert listed.status_code == 200
    assert listed.json()["count"] == 3

    detail = client.get(f"/api/tasks/{task_id}")
    assert detail.status_code == 200
    assert detail.json()["task_id"] == task_id

    val = client.post(f"/api/tasks/{task_id}/validate")
    assert val.status_code == 200
    assert val.json()["valid"] is True

    bench = client.post("/api/benchmark/run", json={})
    assert bench.status_code == 200
    bench_data = bench.json()
    assert bench_data["summary"]["total_tasks"] == 3
    assert bench_data["summary"]["evaluated_tasks"] == 0
    assert bench_data["results"][0]["mode"] == "offline_validation"

    results = client.get("/api/benchmark/results")
    assert results.status_code == 200
    assert len(results.json()["runs"]) == 1


def test_inspect_endpoint_without_key_returns_honest_status(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("AUTOSIGHT_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("NVIDIA_API_KEY", "")
    app = create_app()
    client = TestClient(app)

    buf = io.BytesIO()
    Image.new("RGB", (64, 64), color=(30, 34, 40)).save(buf, format="PNG")
    buf.seek(0)

    resp = client.post(
        "/api/inspect",
        files={"file": ("engine_test.png", buf, "image/png")},
        data={"user_notes": "Check battery terminal"},
    )
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["observation"]["success"] is False
    assert "NVIDIA_API_KEY" in (payload["observation"]["error_message"] or "")


def test_api_security_and_error_handling(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("AUTOSIGHT_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("NVIDIA_API_KEY", "")
    app = create_app()
    client = TestClient(app)

    # Invalid task_id format (path traversal attempt)
    bad_task = client.get("/api/tasks/..%2F..%2Fsecret")
    assert bad_task.status_code in (400, 404)

    # Non-existent valid task_id
    missing_task = client.get("/api/tasks/AUTO_9999")
    assert missing_task.status_code == 404

    # Corrupt / non-image bytes with .png extension
    corrupt_resp = client.post(
        "/api/inspect",
        files={"file": ("fake.png", io.BytesIO(b"not-a-real-image"), "image/png")},
        data={"user_notes": ""},
    )
    assert corrupt_resp.status_code == 400

    # Invalid export filename
    bad_export = client.get("/api/benchmark/export/secret.txt")
    assert bad_export.status_code == 404

    invalid_prefix = client.post(
        "/api/benchmark/run",
        json={"export_prefix": "../outside"},
    )
    assert invalid_prefix.status_code == 422


def test_inspection_upload_limit_is_checked_before_image_decode(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("AUTOSIGHT_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("NVIDIA_API_KEY", "")
    monkeypatch.setattr("api.main.MAX_UPLOAD_BYTES", 8)
    client = TestClient(create_app())

    resp = client.post(
        "/api/inspect",
        files={"file": ("large.png", io.BytesIO(b"x" * 9), "image/png")},
    )
    assert resp.status_code == 413


def test_counterfactual_pairs_api_endpoints(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("AUTOSIGHT_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("NVIDIA_API_KEY", "")
    client = TestClient(create_app())

    gen = client.post(
        "/api/pairs/generate",
        json={"pair_count": 2, "defect_types": ["oil_stain", "cracked_belt"], "base_seed": 314},
    )
    assert gen.status_code == 200
    data = gen.json()
    assert data["generated_pairs"] == 2
    assert len(data["validations"]) == 2
    assert all(v["valid"] is True for v in data["validations"])

    pair_id = data["pairs"][0]["pair_id"]
    listed = client.get("/api/pairs")
    assert listed.status_code == 200
    assert listed.json()["count"] == 2

    val = client.post(f"/api/pairs/{pair_id}/validate")
    assert val.status_code == 200
    assert val.json()["valid"] is True
    assert val.json()["pixel_checks_passed"] is True

    bench = client.post("/api/benchmark/run", json={})
    assert bench.status_code == 200
    summary = bench.json()["summary"]
    assert "confusion_matrix" in summary
    assert "precision" in summary
    assert "recall" in summary
    assert "f1_score" in summary
    assert "false_positive_rate" in summary
    assert "false_negative_rate" in summary
