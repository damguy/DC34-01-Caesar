import argparse
import re
import sys

COMMON_WORDS = {
    "the",
    "be",
    "to",
    "of",
    "and",
    "in",
    "that",
    "have",
    "it",
    "for",
    "not",
    "on",
    "with",
}
MIN_WORD_LENGTH = 3
GREEN = "\033[92m"
RESET = "\033[0m"


def caesar_decode(text, shift):
    result = ""

    for char in text:
        if char.isalpha():
            base = ord("A") if char.isupper() else ord("a")
            decoded = chr((ord(char) - base - shift) % 26 + base)
            result += decoded
        else:
            result += char
    return result


def contains_common_word(text, common_words=COMMON_WORDS, min_word_length=MIN_WORD_LENGTH):
    words = re.findall(r"[a-z]+", text.lower())
    candidates = {word for word in common_words if len(word) >= min_word_length}

    return any(word in candidates for word in words)


def decode_all_shifts(ciphertext):
    """Yield (shift, decoded_text, is_match) for every Caesar shift."""
    for shift in range(26):
        decoded_text = caesar_decode(ciphertext, shift)
        yield shift, decoded_text, contains_common_word(decoded_text)


def format_result(shift, decoded_text, is_match):
    output = f"Shift {shift}: {decoded_text}"
    if is_match:
        output = f"{GREEN}{output}{RESET}"
    return output


def decode_text(ciphertext, debug=False):
    """Return formatted result lines for a ciphertext.

    By default only shifts containing a common word are returned. When debug
    is enabled every shift is returned, with matches still highlighted green.
    """
    lines = []
    for shift, decoded_text, is_match in decode_all_shifts(ciphertext):
        if debug or is_match:
            lines.append(format_result(shift, decoded_text, is_match))
    return lines


def read_source(args):
    if args.file is not None:
        with open(args.file, "r") as file:
            return file.read().strip()
    return args.string


def build_parser():
    parser = argparse.ArgumentParser(
        description=(
            "Brute-force decode Caesar cipher text. Requires an input source: "
            "either a text file (--file) or an inline string (--string). By "
            "default only shifts containing a common word are printed (in "
            "green). Use --debug to print every shift, with common-word matches "
            "still highlighted in green."
        )
    )
    source = parser.add_mutually_exclusive_group()
    source.add_argument(
        "-f",
        "--file",
        metavar="PATH",
        help="path to a text file containing the cipher text",
    )
    source.add_argument(
        "-s",
        "--string",
        metavar="TEXT",
        help="inline cipher text to decode",
    )
    parser.add_argument(
        "-d",
        "--debug",
        action="store_true",
        help="print all 26 shifts instead of only common-word matches",
    )
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.file is None and args.string is None:
        parser.print_help()
        return 0

    ciphertext = read_source(args)

    for line in decode_text(ciphertext, debug=args.debug):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
