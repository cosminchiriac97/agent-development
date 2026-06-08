import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from pathlib import Path

from extraction_pipeline.pipeline import ExtractionPipeline

SAMPLES_DIR = Path(__file__).parent / "Sampels"
OUTPUT_DIR  = str(Path(__file__).parent / "Output")


def init_database() -> None:
    pipeline = ExtractionPipeline(output_dir=OUTPUT_DIR, persist=True)

    files = sorted(SAMPLES_DIR.iterdir())
    print(f"Found {len(files)} files in Sampels/\n")

    for file in files:   
        print(f"[PROC]  {file.name}")
        try:
            pipeline.process(str(file))
            print(f"  OK   saved to DB + Output/{file.stem}.json")
        except Exception as e:
            print(f"  ERR  {e}")

    print("\nDone.")


if __name__ == "__main__":
    init_database()
