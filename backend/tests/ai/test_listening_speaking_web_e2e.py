"""End-to-End HTTP & Audio Asset Tests for Listening & Speaking Workflows
(MISSION: ZIM-LIVE-LISTENING-SPEAKING-WEB-E2E-ACCEPTANCE-03).
"""

from contextlib import contextmanager
from pathlib import Path
from fastapi.testclient import TestClient

from services.ai_knowledge.app import app, get_optional_current_user
from services.ai_knowledge.auth_service import UserProfile

client = TestClient(app)
ROOT = Path(__file__).resolve().parents[3]


@contextmanager
def as_user(user: UserProfile | None):
    app.dependency_overrides[get_optional_current_user] = lambda: user
    try:
        yield
    finally:
        app.dependency_overrides.pop(get_optional_current_user, None)


STU_A = UserProfile(id="e2e-stu-A", email="e2e_a@zimweb.vn", full_name="E2E Student A", roles=["student"])
STU_B = UserProfile(id="e2e-stu-B", email="e2e_b@zimweb.vn", full_name="E2E Student B", roles=["student"])


def test_real_wav_audio_asset_exists_and_has_valid_riff_header():
    wav_path = ROOT / "frontend" / "public" / "audio" / "ielts-listening-demo-01.wav"
    assert wav_path.exists()
    data = wav_path.read_bytes()
    assert len(data) > 1000
    assert data[:4] == b"RIFF" and data[8:12] == b"WAVE"


def test_listening_e2e_answer_key_hidden_scoring_persistence_and_isolation():
    # 1. Public test fetch hides answer keys
    r_test = client.get("/api/v1/listening/tests/demo-01")
    assert r_test.status_code == 200
    body = r_test.json()
    assert body["audio_url"] == "/audio/ielts-listening-demo-01.wav"
    for q in body["questions"]:
        assert "accepted_answers" not in q
        assert "answer_key" not in q

    # 2. Unauthenticated submit -> 401
    with as_user(None):
        assert client.post("/api/v1/listening/submit", json={"answers": {"ls-q1": "color"}}).status_code == 401

    # 3. Student A submits -> scored & persisted
    with as_user(STU_A):
        r_sub = client.post("/api/v1/listening/submit", json={"answers": {"ls-q1": "  Color! ", "ls-q2": "A", "ls-q3": "fifteen"}})
        assert r_sub.status_code == 200
        assert r_sub.json()["raw_score"] == 2
        r_hist = client.get("/api/v1/listening/attempts")
        assert r_hist.status_code == 200
        assert len(r_hist.json()["attempts"]) >= 1

    # 4. Student B cannot see Student A's attempts
    with as_user(STU_B):
        r_b = client.get("/api/v1/listening/attempts")
        assert r_b.status_code == 200
        assert len(r_b.json()["attempts"]) == 0


def test_speaking_e2e_consent_audio_validation_second_attempt_comparison_and_isolation():
    with as_user(STU_A):
        # Missing consent -> 422
        assert client.post("/api/v1/speaking/submit-audio", json={"transcript": "Hello", "consent_granted": False}).status_code == 422

        # Invalid audio MIME -> 422
        assert client.post(
            "/api/v1/speaking/submit-audio",
            json={"transcript": "Hello", "consent_granted": True, "audio_mime_type": "text/plain", "audio_size_bytes": 100},
        ).status_code == 422

        # Attempt 1 (no audio -> Pronunciation LIMITED_OR_NOT_ASSESSED)
        r1 = client.post(
            "/api/v1/speaking/submit-audio",
            json={"transcript": "Um, like, he go to school every day, uh, because it is good.", "consent_granted": True},
        )
        assert r1.status_code == 200
        assert r1.json()["criteria"]["Pronunciation"]["status"] == "LIMITED_OR_NOT_ASSESSED"

        # Attempt 2 (with real audio -> Pronunciation AUDIO_FEATURES_ANALYZED + comparison improved=True)
        r2 = client.post(
            "/api/v1/speaking/submit-audio",
            json={
                "transcript": "He regularly attends university classes because they help him build strong academic writing skills.",
                "consent_granted": True,
                "audio_mime_type": "audio/webm",
                "audio_size_bytes": 48000,
                "audio_duration_sec": 6.0,
            },
        )
        assert r2.status_code == 200
        assert r2.json()["criteria"]["Pronunciation"]["status"] == "AUDIO_FEATURES_ANALYZED"
        assert r2.json()["comparison_with_previous"]["improved"] is True

        # Persisted across reload/fetch
        r_hist = client.get("/api/v1/speaking/attempts")
        assert len(r_hist.json()["attempts"]) >= 2

    # Student B isolated
    with as_user(STU_B):
        assert len(client.get("/api/v1/speaking/attempts").json()["attempts"]) == 0
