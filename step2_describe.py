import os
import json
import base64
from pathlib import Path
from dotenv import load_dotenv
from openai import AzureOpenAI

# Load Azure credentials
load_dotenv()

client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version="2024-12-01-preview"
)
deployment_name = "gpt-4o-mini"

# Prompt template
# Prompt template
def get_prompt(image_name: str) -> str:
    return (
        f"The file `{image_name}` is a screenshot from a user interface guide. "
        "Describe ONLY what is visually present in the image, using exact text from the UI whenever possible. "
        "Your goal is to create a neutral and detailed documentation-style description for SOP/training.\n\n"

        "Structure your answer using the following sections:\n\n"

        "1. **Overall Context:**\n"
        "   - Application or website name (quote exactly if visible).\n"
        "   - Screen title, tab, or breadcrumb (quote exactly if visible).\n\n"

        "2. **Interactive Elements:**\n"
        "   - List ALL visible buttons, dropdowns, textboxes, icons, checkboxes, etc.\n"
        "   - For each element, quote the exact **label** or **placeholder text**.\n"
        "   - Include their **relative position** (e.g., top-right, center-bottom).\n\n"

        "3. **Callouts & Annotations:**\n"
        "   - Mention any numbers, arrows, or boxes that point to UI components.\n"
        "   - Describe what each callout points to, exactly.\n\n"

        "4. **Visible Instructions / Steps (if present):**\n"
        "   - Quote any visible instructional steps (e.g., 'Step 1', numbered guides).\n"
        "   - Do NOT infer steps. Only describe what is seen.\n\n"

        "5. **Static Text & Labels:**\n"
        "   - Include all visible headings, section names, field labels, and tooltips.\n"
        "   - Quote them exactly.\n\n"

        "6. **Layout & Visual Grouping:**\n"
        "   - Describe how elements are visually grouped (e.g., all controls in left panel).\n"
        "   - Avoid guessing functionality; just describe arrangement.\n\n"

        "**DO NOT:**\n"
        "- Assume functionality (e.g., 'user can click this to...').\n"
        "- Infer workflows or actions.\n"
        "- Use placeholders like 'Type A' unless they are visually present in the image.\n\n"

        "**Only describe exactly what you SEE. Use quotes wherever possible.**"
    )

def encode_image_to_base64(image_path: str) -> str:
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

def add_image_description(image_folder: str, json_path: str):
    json_path = Path(json_path)
    image_folder = Path(image_folder)

    with open(json_path, "r", encoding="utf-8") as f:
        sop_data = json.load(f)

    input_token_list = []
    output_token_list = []
    total_token_list = []
    for step in sop_data.get("steps", []):
        for img in step.get("images", []):
            image_name = img["file"]
            image_path = image_folder / image_name

            if not image_path.exists():
                print(f"❌ Image not found: {image_path} - marking as NA")
                img["description"] = "NA"
                continue

            print(f"🔍 Processing: {image_name}")
            prompt = get_prompt(image_name)
            image_b64 = encode_image_to_base64(str(image_path))

            try:
                response = client.chat.completions.create(
                    model=deployment_name,
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {"type": "text", "text": prompt},
                                {"type": "image_url", "image_url": {
                                    "url": f"data:image/jpeg;base64,{image_b64}"}
                                }
                            ]
                        }
                    ],
                    temperature=0.1,
                    max_tokens=1000
                )

                img["description"] = response.choices[0].message.content.strip()

                # Extract token usage
                if hasattr(response, "usage"):
                    input_token = response.usage.prompt_tokens
                    output_token = response.usage.prompt_tokens
                    total_token = response.usage.total_tokens
                    print("Input tokens:", input_token)
                    print("Output tokens:", output_token)
                    print("Total tokens:", total_token)
                    input_token_list.append(input_token)
                    output_token_list.append(output_token)
                    total_token_list.append(total_token)
                else:
                    print("Token usage info not found in response.")

            except Exception as e:
                print(f"❌ Failed: {image_name} - {e}")
                img["description"] = f"Error: {e}"

    # Save back to the same JSON
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(sop_data, f, indent=2)

    print(f"\n✅ JSON updated with descriptions: {json_path}")

    return input_token_list, output_token_list, total_token_list

# === Example usage ===
if __name__ == "__main__":
    image_folder = r"sop_outputs\DOC_UPLOAD_SOP\images"
    json_file = r"sop_outputs\DOC_UPLOAD_SOP\DOC_UPLOAD_SOP_structured.json"
    input_token_list, output_token_list, total_token_list = add_image_description(image_folder, json_file)
    average_input_token = sum(input_token_list) / len(input_token_list) if input_token_list else 0
    average_output_token = sum(output_token_list) / len(output_token_list) if output_token_list else 0
    average_total_token = sum(total_token_list) / len(total_token_list) if total_token_list else 0
    print('average input tokens : ', int(average_input_token))
    print('average output tokens : ', int(average_output_token))
    print('average total tokens : ', int(average_total_token))


'''
DOC UPLOAD SOP:
average input tokens :  26590
average output tokens :  26590
average total tokens :  27063
'''