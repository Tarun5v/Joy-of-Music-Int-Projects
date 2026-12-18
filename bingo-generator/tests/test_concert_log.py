from app.models import BingoSheet
from tests.test_question_bank import bank
from tests.test_admin_progress import make_sheet
from tests.auth_helpers import session_cookie_value
from app import auth


def test_concert_required_and_entry_persists(bank):
    client, sessions = bank
    make_sheet(sessions)
    client.cookies.set(auth.SESSION_COOKIE_NAME, session_cookie_value("student@example.com"))
    path = "/dashboard/sheet/CB-EVALUATE/concerts"
    song = {"kind": "tracking", "concert": "C1", "cell": "B1", "song": "Song", "ragam": "Atana"}
    assert client.post(path, data=song).status_code == 422
    assert client.post(path, data={"kind": "concert", "date": "2026-12-17", "artist": "Artist"}).status_code == 200
    assert client.post(path, data=song).status_code == 200
    assert client.post(path, data=song).status_code == 422
    assert client.post(path, data={**song, "cell": "C3"}).status_code == 422
    with sessions() as db:
        sheet = db.query(BingoSheet).one()
        assert sheet.concert_log["entries"][0]["song"] == "Song"
        assert "B1" in sheet.marked
        sheet.evaluation_status = "locked"
        db.commit()
    assert client.post(path, data={**song, "cell": "B2"}).status_code == 403


def test_edit_saved_concert_and_song_without_duplicates(bank):
    client, sessions = bank
    make_sheet(sessions)
    client.cookies.set(auth.SESSION_COOKIE_NAME, session_cookie_value("student@example.com"))
    path = "/dashboard/sheet/CB-EVALUATE/concerts"
    concert = {"kind": "concert", "date": "2026-12-17", "artist": "Artist"}
    song = {"kind": "tracking", "concert": "C1", "cell": "B1", "song": "Song", "ragam": "Atana"}
    assert client.post(path, data=concert).status_code == 200
    assert client.post(path, data=song).status_code == 200
    page = client.post(path, data={**concert, "edit_id": "C1", "artist": "Corrected artist"})
    assert page.status_code == 200 and "Save concert changes" in page.text
    assert client.post(path, data={**song, "edit_id": "B1", "song": "Corrected song"}).status_code == 200
    with sessions() as db:
        sheet = db.query(BingoSheet).one()
        assert len(sheet.concert_log["concerts"]) == len(sheet.concert_log["entries"]) == 1
        assert sheet.concert_log["concerts"][0]["artist"] == "Corrected artist"
        assert sheet.concert_log["entries"][0]["song"] == "Corrected song"
        assert "B1" in sheet.marked
        sheet.evaluation_statuses = {"B1": "uncompleted"}
        db.commit()
    assert client.post(path, data={**song, "edit_id": "B1"}).status_code == 422
    assert client.post(path, data={**concert, "edit_id": "C99"}).status_code == 422
    assert client.post(path, data={**song, "edit_id": "B1", "cell": "B2"}).status_code == 422


def test_multiple_concerts_and_changing_a_songs_concert(bank):
    client, sessions = bank
    make_sheet(sessions)
    client.cookies.set(auth.SESSION_COOKIE_NAME, session_cookie_value("student@example.com"))
    path = "/dashboard/sheet/CB-EVALUATE/concerts"
    for artist in ("First artist", "Second artist"):
        assert client.post(path, data={"kind": "concert", "date": "2026-12-17", "artist": artist}).status_code == 200
    song = {"kind": "tracking", "concert": "C2", "cell": "B1", "song": "Song", "ragam": "Atana"}
    assert client.post(path, data=song).status_code == 200
    assert client.post(path, data={**song, "concert": "C1", "edit_id": "B1"}).status_code == 200
    assert client.post(path, data={**song, "concert": "C99", "edit_id": "B1"}).status_code == 422
    with sessions() as db:
        sheet = db.query(BingoSheet).one()
        assert [item["id"] for item in sheet.concert_log["concerts"]] == ["C1", "C2"]
        assert len(sheet.concert_log["entries"]) == 1
        assert sheet.concert_log["entries"][0]["concert"] == "C1"
        assert "B1" in sheet.marked


def test_delete_entries_reopens_square_and_preserves_concert_ids(bank):
    client, sessions = bank
    make_sheet(sessions)
    client.cookies.set(auth.SESSION_COOKIE_NAME, session_cookie_value("student@example.com"))
    path = "/dashboard/sheet/CB-EVALUATE/concerts"
    concert = {"kind": "concert", "date": "2026-12-17", "artist": "Artist"}
    song = {"kind": "tracking", "concert": "C1", "cell": "B1", "song": "Song", "ragam": "Atana"}
    delete_concert = {"kind": "concert", "edit_id": "C1", "action": "delete"}
    delete_song = {"kind": "tracking", "edit_id": "B1", "action": "delete"}
    assert client.post(path, data=concert).status_code == 200
    assert client.post(path, data=song).status_code == 200
    assert client.post(path, data=delete_concert).status_code == 422
    assert client.post(path, data=delete_song).status_code == 200
    with sessions() as db:
        sheet = db.query(BingoSheet).one()
        assert sheet.concert_log["entries"] == []
        assert "B1" not in sheet.marked
        assert "A1" in sheet.marked and "C3" in sheet.marked
    assert client.post(path, data=delete_song).status_code == 422
    assert client.post(path, data=delete_concert).status_code == 200
    assert client.post(path, data=concert).status_code == 200
    with sessions() as db:
        sheet = db.query(BingoSheet).one()
        assert [item["id"] for item in sheet.concert_log["concerts"]] == ["C2"]
        sheet.evaluation_status = "locked"
        db.commit()
    assert client.post(path, data={"kind": "concert", "edit_id": "C2", "action": "delete"}).status_code == 403


def test_move_song_to_open_square_updates_progress(bank):
    client, sessions = bank
    make_sheet(sessions)
    client.cookies.set(auth.SESSION_COOKIE_NAME, session_cookie_value("student@example.com"))
    path = "/dashboard/sheet/CB-EVALUATE/concerts"
    assert client.post(path, data={"kind": "concert", "date": "2026-12-17", "artist": "Artist"}).status_code == 200
    song = {"kind": "tracking", "concert": "C1", "cell": "B1", "song": "Song", "ragam": "Atana"}
    assert client.post(path, data=song).status_code == 200
    for occupied in ("A1", "C3"):
        assert client.post(path, data={**song, "edit_id": "B1", "cell": occupied}).status_code == 422
    assert client.post(path, data={**song, "edit_id": "B1", "cell": "B2"}).status_code == 200
    with sessions() as db:
        sheet = db.query(BingoSheet).one()
        assert sheet.concert_log["entries"][0]["cell"] == "B2"
        assert "B1" not in sheet.marked and "B2" in sheet.marked
        assert "A1" in sheet.marked and sheet.mcq_solved
        sheet.evaluation_statuses = {"B3": "na"}
        db.commit()
    assert client.post(path, data={**song, "edit_id": "B2", "cell": "B3"}).status_code == 422
    assert client.post(path, data={**song, "edit_id": "B1", "cell": "B4"}).status_code == 422
