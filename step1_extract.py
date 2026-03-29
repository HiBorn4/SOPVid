import os
import fitz  # PyMuPDF
import re
import json
from pathlib import Path
from dotenv import load_dotenv
from openai import AzureOpenAI

# --- Load Azure credentials ---
load_dotenv()
client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version="2024-12-01-preview"
)
deployment_name = "gpt-4o-mini"   # Use your deployment name
input_token_list = []
output_token_list = []
total_token_list = []

def extract_text_and_images_pagewise(pdf_path: str, output_base_dir: str = "./sop_outputs"):
    import io
    from pathlib import Path
    import fitz  # PyMuPDF
    from PIL import Image
    import re

    pdf_path = Path(pdf_path)
    sop_name = pdf_path.stem.strip().replace(" ", "_").replace("-", "_")
    output_dir = Path(output_base_dir) / sop_name
    image_dir = output_dir / "images"
    json_output_path = output_dir / f"{sop_name}_structured.json"
    markdown_output_path = output_dir / f"{sop_name}_text.md"

    image_dir.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(pdf_path)

    pages_data = []
    all_md = []

    for page_num, page in enumerate(doc, start=1):
        # --- Text extraction: preserve sequence using blocks ---
        blocks = page.get_text("blocks")
        sorted_blocks = sorted(blocks, key=lambda b: (round(b[1], 1), round(b[0], 1)))
        page_text = "\n".join(b[4].strip() for b in sorted_blocks if b[4].strip())

        images_on_page = []

        # --- Extract all images on the page, in order of appearance ---
        image_list = page.get_images(full=True)
        if image_list:
            print(f"[+] Found a total of {len(image_list)} images in page {page_num}")
        else:
            print("[!] No images found on page", page_num)
        for image_index, img in enumerate(image_list, start=1):
            xref = img[0]
            try:
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                ext = base_image["ext"]
                image_name = f"{sop_name}_page{page_num}_img{image_index}.{ext}"
                image_path = image_dir / image_name

                # Try using PIL to open and re-save (for formats like PNG, JPEG, etc.)
                try:
                    image = Image.open(io.BytesIO(image_bytes))
                    image.save(open(image_path, "wb"))
                except Exception:
                    with open(image_path, "wb") as f:
                        f.write(image_bytes)
                images_on_page.append({
                    "file": image_name,
                    "path": str(image_path),
                    "description": ""
                })
            except Exception as e:
                print(f"⚠️ Failed to save image {xref} on page {page_num}: {e}")

        # Collect text for markdown
        all_md.append(f"## Page {page_num}\n\n{text_cleanup(page_text)}\n")

        pages_data.append({
            "page": page_num,
            "text": page_text,
            "images": images_on_page
        })

    # Write markdown file
    with open(markdown_output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(all_md))
    print(f"✅ Markdown text saved to {markdown_output_path}")

    return pages_data, json_output_path

def text_cleanup(text):
    import re
    return re.sub(r'\n{3,}', '\n\n', text.strip())


def call_gpt4o_for_steps(client, deployment_name, page_num, page_text):
    system_msg = (
        "You are a business process assistant helping to prepare training steps for Mahindra's MSetu Supplier Portal.\n"
        "Your only task is to group extracted SOP text into logical user steps, without changing any wording or rephrasing the text.\n"
        "- Do not summarize, paraphrase, or rewrite any extracted text.\n"
        "- Do not omit or invent any instructions or bullets.\n"
        "- The text you add to the 'text' field of the output JSON must be a direct copy-paste of the extracted lines, unchanged, "
        "but can combine multiple lines/bullets if they belong to the same logical user action/screen.\n"
        "- For each page, group the extracted lines into meaningful steps as would be narrated in a video (e.g., 'Login to MSetu Portal', "
        "'Clicking on Transaction and Self Service', 'Mass Upload', 'Select Date Range and ASN Type', etc).\n"
        "- A step may combine several related lines (including bullet points, instructions, or short notes) from the same page, but never changes their actual text content.\n"
        "- If bullet points or notes directly follow an instruction, include them together in the same step.\n"
        "- Only break steps when the user is clearly moving to a new action, form, or screen.\n"
        "- The JSON structure must be exactly as below for each step, filling in page number and text for each step. "
        "'images', 'narration', 'audio_file', 'audio_path' must be included (leave blank or empty if unsure).\n"
        "Output schema:\n"
        "[{\"step_no\": <integer, sequential, starting from 1 on the first page>, \"page\": <page number>, \"text\": \"<copy-pasted block of original extracted text (no rewriting, just grouping)>\", \"images\": [], \"narration\": \"\", \"audio_file\": \"\", \"audio_path\": \"\" } ...]\n"
        "Instructions:\n"
        "- Review all the extracted lines for this page.\n"
        "- Decide the best way to group them into human-usable, logical training steps.\n"
        "- For each step, paste the original lines exactly as extracted, joined by newlines or spaces as needed, but never alter or paraphrase.\n"
        "- Do not add extra explanation or context. Only provide the JSON."
    )
    user_msg = (
        f"Here is the extracted text from page {page_num} of the 'DOC UPLOAD SOP' (includes lines and bullet points, as-is):\n"
        "```\n"
        f"{page_text}\n"
        "```\n"
        "Please group this extracted text into logical training steps, only combining lines where it makes sense to treat them as a single user action or screen. "
        "Follow the instructions above and output the JSON list of steps."
    )
    response = client.chat.completions.create(
        model=deployment_name,
        messages=[
            {"role": "system", "content": system_msg},
            {"role": "user", "content": user_msg}
        ],
        temperature=0.1,
        max_tokens=2048,
    )

    if hasattr(response, "usage"):
        input_token = response.usage.prompt_tokens
        output_token = response.usage.prompt_tokens
        total_token = response.usage.total_tokens
        input_token_list.append(input_token)
        output_token_list.append(output_token)
        total_token_list.append(total_token)

    response_content = response.choices[0].message.content
    return response_content, input_token_list, output_token_list, total_token_list

def main(pdf_path):
    # --- Step 1: Extract text and images pagewise (markdown also saved here) ---
    pages_data, json_output_path = extract_text_and_images_pagewise(pdf_path)

    # --- Step 2: Use GPT-4o Mini to group steps per page ---
    all_steps = []
    running_step_no = 1
    for page in pages_data:
        gpt_steps_json, input_token_list, output_token_list, total_token_list = call_gpt4o_for_steps(
            client, deployment_name, page["page"], page["text"]
        )
        try:
            # Remove possible code block markers from LLM response
            gpt_steps_json_clean = re.sub(r"^```json|```$", "", gpt_steps_json.strip(), flags=re.MULTILINE)
            steps = json.loads(gpt_steps_json_clean)
            # Assign real images from page to the step (if needed, attach all images to all steps for that page)
            for step in steps:
                step["images"] = page["images"]  # Attach all images on this page
                step["step_no"] = running_step_no
                running_step_no += 1
                step["narration"] = step.get("narration", "")
                step["audio_file"] = step.get("audio_file", "")
                step["audio_path"] = step.get("audio_path", "")
            all_steps.extend(steps)
        except Exception as e:
            print(f"❌ Failed to parse LLM steps JSON for page {page['page']}: {e}\nContent:\n{gpt_steps_json}")

    # --- Step 3: Save final structured SOP ---
    output_json = {
        "sop_name": Path(pdf_path).stem.strip().replace(" ", "_").replace("-", "_"),
        "steps": all_steps
    }
    with open(json_output_path, "w", encoding="utf-8") as f:
        json.dump(output_json, f, indent=2, ensure_ascii=False)
    print(f"✅ JSON structured SOP saved to {json_output_path}")
    return json_output_path, input_token_list, output_token_list, total_token_list

# === Example usage ===
if __name__ == "__main__":
    sop_path = r"SOPS_NEW\ASN_CREATION_SOP_NEW.pdf"  # Change to your SOP path
    json_output_path, input_token_list, output_token_list, total_token_list = main(sop_path)
    average_input_token = sum(input_token_list) / len(input_token_list) if input_token_list else 0
    average_output_token = sum(output_token_list) / len(output_token_list) if output_token_list else 0
    average_total_token = sum(total_token_list) / len(total_token_list) if total_token_list else 0
    print('average input tokens : ', int(average_input_token))
    print('average output tokens : ', int(average_output_token))
    print('average total tokens : ', int(average_total_token))
