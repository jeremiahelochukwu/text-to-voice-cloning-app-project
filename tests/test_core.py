import pytest  # Imported for testing; applied for unit tests.
import os  # For file checks; applied for cleanup.
from core import record_audio, enhance_audio, clone_synthesize, create_project, update_project, get_history, search_history, load_project, generate_waveform  # Imports functions.

@pytest.fixture  # Setup; applied for reusable resources.
def temp_db():  # Fixture.
    import sqlite3  # Local import; applied for in-memory DB.
    conn = sqlite3.connect(':memory:')  # In-memory DB; applied for isolation.
    yield conn  # Yields for tests.
    conn.close()  # Cleans up.

def test_create_project(temp_db):  # Tests project creation.
    global conn, c  # Overrides globals; applied for isolation.
    conn = temp_db
    c = conn.cursor()
    pid = create_project("Test", "Notes")  # Creates.
    assert pid == 1  # Checks ID.
    assert len(get_history()) == 1  # Checks count.

def test_record_audio(monkeypatch):  # Tests recording with mock.
    def mock_open(*args, **kwargs): pass  # Mocks stream.
    monkeypatch.setattr(pyaudio.PyAudio, 'open', mock_open)  # Patches.
    filename = record_audio(1, "test")  # Records.
    assert os.path.exists(filename)  # Checks file.
    os.remove(filename)  # Cleans up.

def test_enhance_audio():  # Tests enhancement.
    dummy_wav = "tests/dummy.wav"  # Dummy file (create manually).
    enhanced = enhance_audio(dummy_wav, "test")  # Enhances.
    assert os.path.exists(enhanced)  # Checks output.
    os.remove(enhanced)  # Cleans up.

def test_clone_synthesize():  # Tests synthesis.
    dummy_ref = "tests/dummy.wav"  # Dummy input.
    mp3, _ = clone_synthesize(dummy_ref, "Test text", "test", "neutral")  # Synthesizes.
    assert os.path.exists(mp3)  # Checks.
    os.remove(mp3)  # Cleans up.

def test_search_history(temp_db):  # Tests search.
    conn = temp_db
    c = conn.cursor()
    create_project("Foo", "Bar note")  # Adds data.
    results = search_history("Foo")  # Searches.
    assert len(results) == 1  # Checks match.
    results = search_history("nonexistent")  # Negative test.
    assert len(results) == 0  # Checks no match.

def test_generate_waveform():  # Tests waveform.
    dummy_wav = "tests/dummy.wav"  # Dummy.
    img = generate_waveform(dummy_wav)  # Generates.
    assert os.path.exists(img)  # Checks.
    os.remove(img)  # Cleans up.

def test_update_project(temp_db):  # Tests update.
    conn = temp_db
    c = conn.cursor()
    pid = create_project("Test", "Notes")  # Creates.
    update_project(pid, notes="Updated")  # Updates.
    proj = load_project(pid)  # Loads.
    assert proj[6] == "Updated"  # Checks change.

def test_error_handling_record():  # Tests error path.
    with pytest.raises(ValueError):  # Expects exception.
        record_audio(-1, "test")  # Invalid duration.