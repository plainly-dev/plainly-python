"""Checks on unittest.mock test doubles, written as sentences."""
from unittest.mock import MagicMock, Mock

import pytest

from plainly import PlainlyError, expect, recorder


def sentences():
    return [r.sentence for r in recorder.drain()]


def test_called_with_reads_as_a_sentence():
    recorder.drain()
    mailer = Mock()
    mailer("ann@example.com")
    expect(mailer).should.have_been_called_with("ann@example.com")
    assert sentences() == ["mailer should have been called with 'ann@example.com'"]


def test_called_with_matches_any_call_and_keyword_arguments():
    mailer = Mock()
    mailer("bob@example.com")
    mailer("ann@example.com", subject="Hi")
    expect(mailer).should.have_been_called_with("ann@example.com", subject="Hi")
    with pytest.raises(PlainlyError) as info:
        expect(mailer).should.have_been_called_with("ann@example.com")
    assert "it was called 2 times: ('bob@example.com'); ('ann@example.com', subject='Hi')" in str(info.value)


def test_called_with_no_arguments():
    recorder.drain()
    ping = Mock()
    ping()
    expect(ping).should.have_been_called_with()
    assert sentences() == ["ping should have been called with no arguments"]


def test_called_once_and_times():
    recorder.drain()
    send = Mock()
    send(1)
    expect(send).should.have_been_called_once()
    expect(send).should.have_been_called_times(1)
    send(2)
    expect(send).should.have_been_called_times(2)
    assert sentences() == [
        "send should have been called once",
        "send should have been called once",
        "send should have been called 2 times",
    ]
    with pytest.raises(PlainlyError) as info:
        expect(send).should.have_been_called_once()
    assert "it was called 2 times: (1); (2)" in str(info.value)


def test_never_called_and_negation():
    recorder.drain()
    alarm = MagicMock()
    expect(alarm).should.have_never_been_called()
    expect(alarm).should.not_.have_been_called()
    assert sentences() == ["alarm should have never been called", "alarm should not have been called"]
    with pytest.raises(PlainlyError) as info:
        expect(alarm).should.have_been_called()
    assert "but it was never called" in str(info.value)
    alarm("fire")
    with pytest.raises(PlainlyError) as info:
        expect(alarm).should.have_never_been_called()
    assert "it was called once: ('fire')" in str(info.value)


def test_mock_methods_and_explicit_labels():
    recorder.drain()
    mailer = Mock()
    mailer.send("ann@example.com")
    expect(mailer.send).should.have_been_called_with("ann@example.com")
    expect(mailer.send, "the mailer").must.have_been_called_once()
    assert sentences() == [
        "mailer.send should have been called with 'ann@example.com'",
        "the mailer must have been called once",
    ]


def test_non_mock_is_a_usage_error():
    with pytest.raises(TypeError) as info:
        expect(len).should.have_been_called()
    assert "needs a mock" in str(info.value)
