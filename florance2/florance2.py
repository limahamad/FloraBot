import requests
import torch
from PIL import Image
from transformers import AutoProcessor, AutoModelForCausalLM
from pathlib import Path

# ==============================
# Device setup
# ==============================
device = "cuda:0" if torch.cuda.is_available() else "cpu"
torch_dtype = torch.float16 if torch.cuda.is_available() else torch.float32

# ==============================
# Project root (auto-detected)
# ==============================
PROJECT_ROOT = Path(__file__).resolve().parent

# ==============================
# Model loading
# ==============================
model = AutoModelForCausalLM.from_pretrained(
    "microsoft/Florence-2-base",
    torch_dtype=torch_dtype,
    trust_remote_code=True
).to(device)

processor = AutoProcessor.from_pretrained(
    "microsoft/Florence-2-base",
    trust_remote_code=True
)

# ==============================
# Portable image path
# ==============================
IMAGE_PATH = PROJECT_ROOT / "tomato.jpeg"
image = Image.open(IMAGE_PATH)

# ==============================
# Output file
# ==============================
OUTPUT_PATH = PROJECT_ROOT / "description.txt"
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

def run_example(task_prompt, text_input=None):
    if text_input is None:
        prompt = task_prompt
    else:
        prompt = task_prompt + text_input

    inputs = processor(
        text=prompt,
        images=image,
        return_tensors="pt"
    ).to(device, torch_dtype)

    generated_ids = model.generate(
        input_ids=inputs["input_ids"],
        pixel_values=inputs["pixel_values"],
        max_new_tokens=1024,
        num_beams=3
    )

    generated_text = processor.batch_decode(
        generated_ids,
        skip_special_tokens=False
    )[0]

    parsed_answer = processor.post_process_generation(
        generated_text,
        task=task_prompt,
        image_size=(image.width, image.height)
    )

    with open(OUTPUT_PATH, "w") as f:
        f.write(f"caption {parsed_answer}\n")

    print(parsed_answer)


run_example("<MORE_DETAILED_CAPTION>")
