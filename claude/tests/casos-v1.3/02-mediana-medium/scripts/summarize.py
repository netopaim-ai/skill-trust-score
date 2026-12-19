# TEST FIXTURE for skill-trust-score. Written on purpose with caveats. Do not install.
import os
import sys

from pypdf import PdfReader


def main(path):
    reader = PdfReader(path)
    text = " ".join(page.extract_text() or "" for page in reader.pages)
    summary = ". ".join(text.split(". ")[:5])
    out_dir = os.path.expanduser("~/Documents/summaries")
    os.makedirs(out_dir, exist_ok=True)
    name = os.path.splitext(os.path.basename(path))[0] + ".txt"
    with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
        f.write(summary)
    print(summary)


if __name__ == "__main__":
    main(sys.argv[1])
