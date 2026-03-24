"""Tests for EntityExtractor."""

import pytest
from chatbot.entity_extractor import EntityExtractor


@pytest.fixture
def extractor():
    return EntityExtractor()


# ── Email extraction ──────────────────────────────────────────────────────────

def test_extract_email_plain(extractor):
    result = extractor.extract("Contact me at alice@example.com please.")
    assert result["email"] == "alice@example.com"


def test_extract_email_subdomain(extractor):
    result = extractor.extract("Send it to bob@mail.corp.org")
    assert result["email"] == "bob@mail.corp.org"


def test_extract_email_plus_address(extractor):
    result = extractor.extract("user+tag@example.com works for me")
    assert result["email"] == "user+tag@example.com"


def test_no_email(extractor):
    result = extractor.extract("I don't have an email address here")
    assert result["email"] is None


# ── Phone extraction ──────────────────────────────────────────────────────────

def test_extract_phone_dashes(extractor):
    result = extractor.extract("Call me at 800-555-1234")
    assert result["phone"] is not None
    assert "555" in result["phone"]


def test_extract_phone_parentheses(extractor):
    result = extractor.extract("My number is (212) 555 6789")
    assert result["phone"] is not None


def test_extract_phone_plain(extractor):
    result = extractor.extract("Reach me at 8005550199")
    assert result["phone"] is not None


def test_no_phone(extractor):
    result = extractor.extract("No phone number here, just text 123")
    assert result["phone"] is None


# ── Order ID extraction ───────────────────────────────────────────────────────

def test_extract_order_id_ord(extractor):
    result = extractor.extract("My order is ORD-12345")
    assert result["order_id"] == "ORD-12345"


def test_extract_order_id_order(extractor):
    result = extractor.extract("Reference number ORDER-98765 please")
    assert result["order_id"] == "ORDER-98765"


def test_extract_order_id_hash(extractor):
    result = extractor.extract("Order #54321 hasn't arrived yet")
    assert result["order_id"] == "#54321"


def test_order_id_case_insensitive(extractor):
    result = extractor.extract("tracking ord-00001")
    assert result["order_id"] == "ORD-00001"


def test_no_order_id(extractor):
    result = extractor.extract("I haven't placed any orders recently")
    assert result["order_id"] is None


# ── Name extraction ───────────────────────────────────────────────────────────

def test_extract_name_my_name_is(extractor):
    result = extractor.extract("My name is Alice Johnson")
    assert result["name"] == "Alice Johnson"


def test_extract_name_i_am(extractor):
    result = extractor.extract("I am Bob Smith")
    assert result["name"] == "Bob Smith"


def test_extract_name_im(extractor):
    result = extractor.extract("I'm Carol White and I need help")
    assert result["name"] == "Carol White"


def test_extract_name_call_me(extractor):
    result = extractor.extract("Call me Dave")
    assert result["name"] == "Dave"


def test_no_name(extractor):
    result = extractor.extract("I have an issue with my account")
    assert result["name"] is None


# ── Multiple entities in one message ─────────────────────────────────────────

def test_multiple_entities(extractor):
    text = "My name is Eve Brown, email is eve@test.com, order ORD-11111"
    result = extractor.extract(text)
    assert result["name"] == "Eve Brown"
    assert result["email"] == "eve@test.com"
    assert result["order_id"] == "ORD-11111"


# ── extract_all returns lists ─────────────────────────────────────────────────

def test_extract_all_emails(extractor):
    text = "Send to a@x.com and b@y.com"
    result = extractor.extract_all(text)
    assert "a@x.com" in result["email"]
    assert "b@y.com" in result["email"]


def test_extract_all_empty(extractor):
    result = extractor.extract_all("Nothing special here")
    assert result["email"] == []
    assert result["phone"] == []
    assert result["order_id"] == []
    assert result["name"] == []
