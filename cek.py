import os, tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

if os.environ.get("HERMES_TEST_DB"):
    db = "postgresql://postgres:test@127.0.0.1:5432/hermes_test"
else:
    import pgserver

    db = pgserver.get_server(Path(tempfile.mkdtemp())).get_uri()
os.environ.update(
    XIAOKAI_MODE="telegram",
    DATABASE_URL=db,
    ALLOWED_USER_ID="123",
    TELEGRAM_TOKEN="mock",
    LLM_API_KEY="x",
    LLM_BASE_URL="https://example.org",
    RENDER_EXTERNAL_URL="https://example.org",
)
import main as m

original_ai = m.ai
m.tg = MagicMock()
m.setup()
m.sql("INSERT INTO hermes_memory(lesson) VALUES('old')")
m.setup()
h = m.handle
assert "old" in h("/memori")
print(h("/status"))
h("/proyek Alpha")
h("/catat kode rahasiaX")
assert "old" not in h("/memori")
h("/tambah_skill XYZ | hello")
h("/tambah_skill XYZ | bar")
assert "hello" in h("/versi XYZ")
with patch.object(
    m,
    "ai",
    side_effect=[
        "hi",
        "0\nplan",
        "draft",
        "answer\n[PELAJARAN_BARU]: good\n[SOP_SUBAGENT]: study",
    ],
) as ai:
    assert h("ayo brainstorming") == "hi"
    assert ai.call_count == 1
    assert h("buatkan aplikasi") == "answer"
    assert "good" in h("/memori")
h("/proyek Beta")
assert "answer" not in h("/riwayat") and "rahasiaX" not in h("/memori")
h("/proyek Alpha")
assert "answer" in h("/riwayat")
h("/reset HAPUS Alpha")
assert "good" not in h("/memori")
with patch.object(m.requests, "get") as get:
    r = get.return_value.__enter__.return_value
    r.status_code = 200
    r.iter_content.return_value = iter([b"# Pilot\nabc"])
    pre = h("https://github.com/user/repo")
    assert "pilot" not in m.skills()
    print(h("ya, lanjut"))
    assert "Pilot" in h("/skills")
with patch.object(m.requests, "post") as post:
    r = post.return_value
    r.status_code = 200
    r.json.side_effect = [
        {"choices": [{"message": {"content": ""}}]},
        {"choices": [{"message": {"content": "OK"}}]},
    ]
    assert m.ai("test", "abc", {}) == "OK"
from fastapi.testclient import TestClient

with TestClient(m.app) as c:
    assert c.get("/health").status_code == 200
    assert c.post("/telegram", json={}).status_code == 403
    msg = {
        "message": {
            "from": {"id": 123},
            "chat": {"id": 123, "type": "private"},
            "text": "/skills",
        }
    }
    assert (
        c.post(
            "/telegram", json=msg, headers={"X-Telegram-Bot-Api-Secret-Token": m.SECRET}
        ).status_code
        == 200
    )
    assert "Pilot" in m.tg.call_args.kwargs["text"]
print("ALL PASS")


def check(q, w):
    r = h(q)
    assert w in r, (q, r, w)


check("Kita mulai proyek baru bernama Syncora.", "Ya, lanjut")
check("Ya, lanjut", "aktif: Syncora")
check("Ingat ini baik-baik. Modal awal 123 ribu", "Modal awal")
check("setuju", "Dicatat")
check("apa yang kamu ingat?", "123 ribu")
check("kamu punya kemampuan apa saja?", "Pilot")
check("hapus skill Pilot", "Ya, hapus")
check("ya", "persis")
check("batal", "dibatalkan")
check("Kamu punya kemampuan apa saja?", "Pilot")
check("Lanjutkan proyek alpha", "aktif: Alpha")
check("apa yang kita bahas kemarin?", "Tidak ada")
with patch.object(m, "ai", return_value="Buat tulisan alami"):
    check("Tambahkan kemampuan Humanizer", "Ya, lanjut")
    check("Ya, semuanya", "tersimpan")
    check("Tingkatkan skill coding kamu", "Senior Programmer")
    check("batal", "dibatalkan")
    check("lihat detail skill Humanizer", "alami")
check("hapus ingatan proyek ini", "Ya, hapus")
check("Ya, hapus", "dihapus")
check("panggil saya Bos", "preferensi")
check("ya", "Bos")
check("ingat ini", "Apa yang")
with patch.object(m, "ai", return_value='{"aksi":"catat","nilai":"Rp500"}'):
    check("bisa tolong disimpan Rp500", "Catat di")
    check("batal", "dibatalkan")
print("NATURAL PASS")
m.REPO = "contoh/app"
m.BRANCH = "main"
m.FILES = ["app.py"]
m.SERVICE = "srv-abc"
sha = "a" * 40
calls = []


def fake(host, path, method="GET", body=None):
    calls.append((path, method, body))
    if path.startswith("/git/ref/"):
        return {"object": {"sha": sha}}
    if path.startswith("/contents/"):
        return {
            "type": "file",
            "path": "app.py",
            "encoding": "base64",
            "size": 6,
            "content": "eCA9IDEK",
        }
    if path.startswith("/git/commits/"):
        return {"tree": {"sha": "base"}}
    if path.startswith("/git/trees/"):
        return {"tree": [{"type": "blob", "path": "app.py", "mode": "100644"}]}
    if path == "/pulls":
        return {"html_url": "https://github.com/contoh/app/pull/1"}
    if path == "":
        return {
            "name": "app",
            "repo": "https://github.com/contoh/app.git",
            "branch": "main",
            "autoDeploy": "no",
        }
    if path == "/deploys":
        return {"id": "dep-123", "status": "created"}
    return {"sha": "a" * 40}


m.remote = fake
m.ai = lambda *args: '[{"file":"app.py","old":"x = 1","new":"x = 2"}]'
import re


def draft():
    result = h("Hermes, kembangkan proyek: perbaiki nilai x")
    assert "+x = 2" in result, result
    return re.search("Buat PR [0-9a-f]{8}", result)[0]


code = draft()
check("ya", "frasa")
assert not [i for i in calls if i[1] == "POST"]
check(code, "pull/1")
check(code, "tidak aktif")
assert len([i for i in calls if i[0] == "/pulls"]) == 1
code = draft()
sha = "b" * 40
try:
    h(code)
    raise AssertionError
except m.Problem:
    pass
code = draft()
h("Batal")
check(code, "tidak aktif")
code = re.search("Deploy [0-9a-f]{8}", h("Deploy ke Render"))[0]
check(code, "dep-123")
assert calls[-1][2] == {"commitId": sha}
check("Cek Supabase", "hermes_dev_events")
check("Lihat aktivitas pengembangan", "dep-123")
print("PR PASS")
m.safe_source(open(m.__file__).read())
for t in [
    "-----BEGIN RSA PRIVATE KEY-----",
    'api_key="1234567890abcdefghijk"',
    "postgresql://foo:bar@example.com/db",
]:
    try:
        m.safe_source(t)
        raise AssertionError
    except m.Problem:
        pass
for path in [".env", "other.py", "app.py"]:
    try:
        m.patch_files(
            {"app.py": "x = 1"}, [{"file": path, "old": "x = 1", "new": "if ("}]
        )
        raise AssertionError
    except m.Problem:
        pass
print("SAFETY PASS")
import io, zipfile
from reportlab.pdfgen import canvas

pdf = io.BytesIO()
c = canvas.Canvas(pdf)
c.drawString(50, 720, "Teks uji PDF")
c.save()
assert "Teks uji PDF" in m.document(pdf.getvalue(), "pdf")
doc = io.BytesIO()
with zipfile.ZipFile(doc, "w") as z:
    z.writestr(
        "word/document.xml", '<w:p xmlns:w="urn:test"><w:t>contoh dokumen</w:t></w:p>'
    )
assert m.document(doc.getvalue(), "docx") == "contoh dokumen"
assert "sangatRahasia" not in m.document(b"token=sangatRahasia", "log")
with patch.object(m, "ai", original_ai), patch.object(
    m, "download", return_value=b"\xff\xd8\xffdata"
), patch.object(m.requests, "post") as req, patch.dict(
    os.environ, {"VISION_MODEL": "model-mata"}
):
    req.return_value.status_code = 200
    req.return_value.json.return_value = {
        "choices": [{"message": {"content": "hasil gambar"}}]
    }
    assert m.attachment({"photo": [{}]}) == "hasil gambar"
    msg = req.call_args.kwargs["json"]
    assert msg["model"] == "model-mata" and msg["messages"][1]["content"][1][
        "image_url"
    ]["url"].startswith("data:image/jpeg;base64,")
with patch.object(m, "remote", return_value={"ownerId": "team"}), patch.object(
    m.requests, "get"
) as req, patch.object(m, "ai", return_value="Diagnosis uji") as llm:
    req.return_value.status_code = 200
    req.return_value.json.return_value = {
        "logs": [{"message": "ERROR token=abcdefXYZ"}]
    }
    check("Analisis log Render", "Diagnosis uji")
    assert "abcdefXYZ" not in str(llm.call_args)
check("Perbaiki bug tadi", "Buat PR")
check("batal", "dibatalkan")
with patch.object(m, "ai", return_value='["github","deploy"]'):
    check("apakah GitHub terhubung?", "contoh/app")
code = re.search("Uji [0-9a-f]{8}", h("jalankan pengujian otomatis"))[0]
check(code, "GitHub menerima")
assert calls[-1][0].endswith("dispatches")
with patch.dict(
    os.environ, {"HERMES_TARGETS": '{"toko":{"repo":"contoh/toko","files":["app.py"]}}'}
):
    check("Pilih repo toko", "contoh/toko")
    assert not m.DEVDB and not m.SERVICE
    check("Cek GitHub", "contoh/toko")
    check("Pilih repo utama", "utama")
print("MEDIA, LOG, PERBAIKAN, CI, REPO PASS")
