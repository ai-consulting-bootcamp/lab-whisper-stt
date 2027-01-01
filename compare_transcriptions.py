
import argparse
import difflib
import json
import re
from pathlib import Path


def normalize(text):
    return re.findall(r"\b\w+\b", text.lower())


def word_error_rate(reference, hypothesis):
    reference_words = normalize(reference)
    hypothesis_words = normalize(hypothesis)

    if not reference_words:
        raise ValueError("Reference text must not be empty.")

    previous = list(range(len(hypothesis_words) + 1))

    for i, ref_word in enumerate(reference_words, start=1):
        current = [i]

        for j, hyp_word in enumerate(
            hypothesis_words, start=1
        ):
            cost = 0 if ref_word == hyp_word else 1

            current.append(
                min(
                    previous[j] + 1,
                    current[j - 1] + 1,
                    previous[j - 1] + cost
                )
            )

        previous = current

    return round(
        previous[-1] / len(reference_words) * 100,
        2
    )


def compare_transcriptions(
    unguided,
    guided,
    reference=None
):
    if not normalize(unguided) or not normalize(guided):
        raise ValueError("Transcriptions must not be empty.")

    report = {
        "unguided_word_count": len(normalize(unguided)),
        "guided_word_count": len(normalize(guided)),
        "normalized_exact_match": (
            normalize(unguided) == normalize(guided)
        ),
        "differences": list(
            difflib.ndiff(
                unguided.split(),
                guided.split()
            )
        )
    }

    if reference is not None:
        report["unguided_wer_percent"] = word_error_rate(
            reference,
            unguided
        )

        report["guided_wer_percent"] = word_error_rate(
            reference,
            guided
        )

    return report


def parse_args():
    parser = argparse.ArgumentParser(
        description="Compare guided and unguided transcriptions"
    )

    parser.add_argument(
        "--unguided",
        type=Path,
        required=True
    )

    parser.add_argument(
        "--guided",
        type=Path,
        required=True
    )

    parser.add_argument(
        "--reference",
        type=Path
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("outputs/comparison_report.json")
    )

    parser.add_argument(
        "--overwrite",
        action="store_true"
    )

    return parser.parse_args()


def main():
    args = parse_args()

    try:
        if args.output.exists() and not args.overwrite:
            raise ValueError(
                "Output already exists."
            )

        input_paths = [
            args.unguided,
            args.guided
        ]

        if args.reference is not None:
            input_paths.append(args.reference)

        if any(
            args.output.resolve() == path.resolve()
            for path in input_paths
        ):
            raise ValueError(
                "Output must not replace an input file."
            )

        unguided = args.unguided.read_text(
            encoding="utf-8"
        )

        guided = args.guided.read_text(
            encoding="utf-8"
        )

        reference = None

        if args.reference is not None:
            reference = args.reference.read_text(
                encoding="utf-8"
            )

        report = compare_transcriptions(
            unguided,
            guided,
            reference
        )

        args.output.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        args.output.write_text(
            json.dumps(report, indent=2),
            encoding="utf-8"
        )

        print(json.dumps(report, indent=2))
        print(f"Report saved: {args.output}")

    except (ValueError, OSError) as error:
        raise SystemExit(f"Error: {error}")


if __name__ == "__main__":
    main()
