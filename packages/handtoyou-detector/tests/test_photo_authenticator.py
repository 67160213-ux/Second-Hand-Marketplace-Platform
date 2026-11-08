import io
from PIL import Image, ImageDraw
import pytest
from handtoyou_detector import PhotoAuthenticityInput, PhotoAuthenticator


def _create_white_studio_image() -> bytes:
    """Simulates an e-commerce catalog image with pure white background."""
    img = Image.new("RGB", (300, 300), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)
    # Draw item in the center
    draw.rectangle([80, 80, 220, 220], fill=(50, 50, 180))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def _create_natural_image() -> bytes:
    """Simulates a natural environment photo taken at home on a table."""
    img = Image.new("RGB", (300, 300), color=(140, 110, 80))  # Wooden table
    draw = ImageDraw.Draw(img)
    draw.rectangle([60, 60, 240, 240], fill=(30, 30, 30))  # Product
    # Add table shadow
    draw.ellipse([50, 230, 250, 270], fill=(100, 80, 60))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def _create_image_with_verification_card() -> bytes:
    """Simulates a natural photo with a handwritten verification paper note."""
    img = Image.new("RGB", (300, 300), color=(120, 120, 120))
    draw = ImageDraw.Draw(img)
    draw.rectangle([50, 50, 200, 200], fill=(40, 40, 40))  # Product
    # Paper note with handwritten text
    draw.rectangle([180, 180, 280, 260], fill=(230, 230, 230))
    draw.text((190, 200), "Seller: John\n2026-11-08", fill=(10, 10, 10))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_detects_white_studio_stock_photo():
    authenticator = PhotoAuthenticator()
    img_bytes = _create_white_studio_image()
    res = authenticator.analyze(PhotoAuthenticityInput(image_bytes=img_bytes))

    assert res.is_stock_photo is True
    assert res.stock_photo_confidence >= 0.60
    assert res.badge == "STOCK_SUSPECTED"


def test_detects_natural_environment_photo():
    authenticator = PhotoAuthenticator()
    img_bytes = _create_natural_image()
    res = authenticator.analyze(PhotoAuthenticityInput(image_bytes=img_bytes))

    assert res.is_stock_photo is False
    assert res.is_authentic_real_photo is True
    assert res.badge == "NATURAL_PHOTO"


def test_detects_handwritten_verification_card():
    authenticator = PhotoAuthenticator()
    img_bytes = _create_image_with_verification_card()
    res = authenticator.analyze(PhotoAuthenticityInput(image_bytes=img_bytes))

    assert res.has_verification_tag is True
    assert res.badge == "VERIFIED_REAL_PHOTO"
    assert res.is_authentic_real_photo is True

