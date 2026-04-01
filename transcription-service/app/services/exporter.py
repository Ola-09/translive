import json
from pathlib import Path
from typing import Dict, List

async def export_to_json(data: Dict, output_path: Path):
    with open(output_path, 'w') as f:
        json.dump(data, f, indent=2)

async def export_to_txt(data: Dict, output_path: Path):
    with open(output_path, 'w') as f:
        f.write(data["text"])

async def export_transcription(job_id: str, data: Dict, output_dir: Path):
    json_path = output_dir / f"{job_id}.json"
    txt_path = output_dir / f"{job_id}.txt"

    await export_to_json(data, json_path)
    await export_to_txt(data, txt_path)