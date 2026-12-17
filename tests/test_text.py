from src.ai.text import classify_priority, normalize_text

def test_critical_arabic():
    assert classify_priority("يوجد دخان في المبنى") == "Critical"

def test_critical_english():
    assert classify_priority("Smoke near the entrance") == "Critical"

def test_normal():
    assert classify_priority("Broken sidewalk tile") == "Normal"

def test_normalize():
    assert normalize_text("  HELLO   WORLD ") == "hello world"
