"""Tests for the pypikchr Python API."""

from __future__ import annotations

import pytest

import pypikchr


def test_version_strings():
    assert isinstance(pypikchr.__version__, str)
    assert pypikchr.__version__
    assert isinstance(pypikchr.pikchr_version(), str)


def test_render_basic_box():
    result = pypikchr.render('box "hello"')
    assert isinstance(result, pypikchr.RenderResult)
    assert result.svg.lstrip().startswith("<svg")
    assert result.width > 0
    assert result.height > 0
    assert result.dark_mode is False
    assert result.css_class is None


def test_render_returns_full_svg():
    result = pypikchr.render('circle "x"; arrow; box "y"')
    assert "</svg>" in result.svg


def test_str_conversion_returns_svg():
    result = pypikchr.render('box "hi"')
    assert str(result) == result.svg
    assert len(result) == len(result.svg)


def test_css_class_applied():
    result = pypikchr.render('box "hi"', css_class="diagram-foo")
    assert 'class="diagram-foo"' in result.svg
    assert result.css_class == "diagram-foo"


def test_dark_mode_flag_recorded():
    result = pypikchr.render('box "hi"', dark_mode=True)
    assert result.dark_mode is True
    # Dark mode inverts colors — light mode default stroke is "black", dark
    # mode uses a light stroke. Just check the SVG renders without error.
    assert "<svg" in result.svg


def test_error_raises_pikchr_error():
    with pytest.raises(pypikchr.PikchrError) as excinfo:
        pypikchr.render("@@@ this is not valid pikchr @@@")
    err = excinfo.value
    assert err.message
    assert isinstance(err.message, str)
    assert isinstance(err.html_message, str)


def test_type_error_on_non_string():
    with pytest.raises(TypeError):
        pypikchr.render(123)  # type: ignore[arg-type]


def test_keyword_only_options():
    # Positional options should not be accepted.
    with pytest.raises(TypeError):
        pypikchr.render('box "hi"', "css-class")  # type: ignore[misc]


def test_render_to_file(tmp_path):
    out = tmp_path / "diagram.svg"
    result = pypikchr.render_to_file('box "hello"', out)
    assert out.exists()
    assert out.read_text(encoding="utf-8") == result.svg
    assert "<svg" in out.read_text(encoding="utf-8")


def test_jupyter_repr_hooks():
    result = pypikchr.render('box "j"')
    assert result._repr_svg_() == result.svg
    assert result.svg in result._repr_html_()


def test_repr_is_informative():
    result = pypikchr.render('box "r"')
    text = repr(result)
    assert "RenderResult" in text
    assert "width=" in text
    assert "height=" in text
