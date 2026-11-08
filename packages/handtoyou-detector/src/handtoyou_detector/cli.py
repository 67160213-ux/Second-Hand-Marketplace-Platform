"""Command-line interface (CLI) for HandToYou AI Detection & Intelligence Engine."""

import argparse
import json
import sys
from pathlib import Path
from handtoyou_detector import (
    ChatScanInput,
    DuplicateDetector,
    FraudCheckInput,
    FraudShield,
    MarketplaceTranslator,
    PriceValuationInput,
    PriceValuator,
    ProductCondition,
    SmartDescriptionGenerator,
    SmartDescriptionInput,
    TranslationInput,
    __version__,
)


def main():
    parser = argparse.ArgumentParser(
        prog="handtoyou-detector",
        description=f"HandToYou Open-Source Detection Engine CLI (v{__version__})",
    )
    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

    # Command: scan-chat
    scan_chat_parser = subparsers.add_parser("scan-chat", help="Scan a message for payment/scam patterns")
    scan_chat_parser.add_argument("message", type=str, help="Chat message to evaluate")

    # Command: fraud-check
    fraud_parser = subparsers.add_parser("fraud-check", help="Evaluate listing fraud and price anomaly risk")
    fraud_parser.add_argument("--title", type=str, required=True, help="Listing title")
    fraud_parser.add_argument("--description", type=str, default="", help="Listing description")
    fraud_parser.add_argument("--price", type=float, required=True, help="Listing price in THB")
    fraud_parser.add_argument("--market-price", type=float, default=None, help="Market baseline price in THB")
    fraud_parser.add_argument("--seller-age-days", type=int, default=10, help="Account age in days")
    fraud_parser.add_argument("--verified", action="store_true", help="Seller is verified")

    # Command: estimate-price
    price_parser = subparsers.add_parser("estimate-price", help="Calculate fair second-hand selling valuation")
    price_parser.add_argument("--brand", type=str, default=None, help="Brand name")
    price_parser.add_argument("--model", type=str, default=None, help="Model name")
    price_parser.add_argument(
        "--condition",
        type=str,
        default="GOOD",
        choices=["NEW", "LIKE_NEW", "GOOD", "FAIR", "POOR"],
        help="Condition grade",
    )
    price_parser.add_argument("--original-price", type=float, default=None, help="MSRP or original purchase price")
    price_parser.add_argument("--age-months", type=int, default=6, help="Age of item in months")
    price_parser.add_argument("--defects", type=int, default=0, help="Count of defects or visible flaws")

    # Command: describe
    desc_parser = subparsers.add_parser("describe", help="Generate smart listing copy, selling points, and tags")
    desc_parser.add_argument("--title", type=str, required=True, help="Short title or item name")
    desc_parser.add_argument("--brand", type=str, default=None, help="Brand")
    desc_parser.add_argument("--model", type=str, default=None, help="Model")
    desc_parser.add_argument("--category", type=str, default="General", help="Category name")
    desc_parser.add_argument(
        "--condition",
        type=str,
        default="GOOD",
        choices=["NEW", "LIKE_NEW", "GOOD", "FAIR", "POOR"],
    )
    desc_parser.add_argument("--notes", type=str, default=None, help="Seller raw notes")

    # Command: translate
    trans_parser = subparsers.add_parser("translate", help="Translate commerce text between Thai and English")
    trans_parser.add_argument("text", type=str, help="Text to translate")
    trans_parser.add_argument("--target", type=str, default="en", choices=["en", "th"], help="Target language")

    # Command: hash-image
    hash_parser = subparsers.add_parser("hash-image", help="Compute 64-bit perceptual dHash and aHash for an image")
    hash_parser.add_argument("image_path", type=str, help="Path to image file")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    if args.command == "scan-chat":
        shield = FraudShield()
        result = shield.scan_chat_message(ChatScanInput(message=args.message))
        print(json.dumps(result.model_dump(), indent=2, ensure_ascii=False))

    elif args.command == "fraud-check":
        shield = FraudShield()
        inp = FraudCheckInput(
            title=args.title,
            description=args.description,
            price=args.price,
            market_baseline_price=args.market_price,
            seller_age_days=args.seller_age_days,
            seller_verified=args.verified,
        )
        result = shield.evaluate_listing(inp)
        print(json.dumps(result.model_dump(), indent=2, ensure_ascii=False))

    elif args.command == "estimate-price":
        valuator = PriceValuator()
        inp = PriceValuationInput(
            brand=args.brand,
            model=args.model,
            condition=ProductCondition(args.condition),
            original_price=args.original_price,
            age_months=args.age_months,
            detected_defects_count=args.defects,
        )
        result = valuator.estimate_price(inp)
        print(json.dumps(result.model_dump(), indent=2, ensure_ascii=False))

    elif args.command == "describe":
        describer = SmartDescriptionGenerator()
        inp = SmartDescriptionInput(
            title_short=args.title,
            brand=args.brand,
            model=args.model,
            category_name=args.category,
            condition=ProductCondition(args.condition),
            seller_notes=args.notes,
        )
        result = describer.generate(inp)
        print(json.dumps(result.model_dump(), indent=2, ensure_ascii=False))

    elif args.command == "translate":
        translator = MarketplaceTranslator()
        inp = TranslationInput(text=args.text, target_lang=args.target)
        result = translator.translate(inp)
        print(json.dumps(result.model_dump(), indent=2, ensure_ascii=False))

    elif args.command == "hash-image":
        img_path = Path(args.image_path)
        if not img_path.exists():
            print(f"Error: File '{args.image_path}' not found.", file=sys.stderr)
            sys.exit(1)
        detector = DuplicateDetector()
        img_bytes = img_path.read_bytes()
        hashes = detector.compute_image_hashes(img_bytes)
        print(json.dumps(hashes.model_dump(), indent=2))


if __name__ == "__main__":
    main()
