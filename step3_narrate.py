import json
import os
from dotenv import load_dotenv
from openai import AzureOpenAI

# === Load Azure credentials ===
load_dotenv()

client = AzureOpenAI(
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key=os.getenv("AZURE_OPENAI_KEY"),
    api_version="2024-12-01-preview"
)

input_token_list = []
output_token_list = []
total_token_list = []

def generate_narrative_for_step(step_text, image_descriptions):
    merged_desc = "\n".join(image_descriptions).strip()

    prompt = (
        "You are generating a clean, spoken narration script for a training video based on an SOP.\n\n"
        f"Here is the original instruction text for the step:\n\"\"\"\n{step_text.strip()}\n\"\"\"\n\n"
        f"Here is a factual description of what is shown on screen:\n\"\"\"\n{merged_desc}\n\"\"\"\n\n"
        "Using the above information, generate a simple, friendly, and human-like narration.\n"
        "The output must:\n"
        "- Be plain text (no Markdown, no **bold**, ## headers, or special characters)\n"
        "- Avoid background music cues, '[Pause]' instructions, or '[Voiceover Script]'\n"
        "- Avoid repeating the original text word-for-word\n"
        "- Use natural, spoken English like a trainer guiding a learner\n"
        "- Speak directly and clearly, as if instructing someone looking at the screen\n"
        "- Break content into natural spoken segments (sentences and short paragraphs)\n"
    )

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a professional SOP video narrator."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            max_tokens=500
        )
        content = response.choices[0].message.content if response.choices else None

        # Print input tokens, output tokens, and total tokens
        usage = getattr(response, "usage", None)
        prompt_tokens = usage.prompt_tokens if usage else None
        completion_tokens = usage.completion_tokens if usage else None
        total_tokens = usage.total_tokens if usage else None
        response_content = content.strip() if content else ""
        return response_content, prompt_tokens, completion_tokens, total_tokens

    except Exception as e:
        print(f"❌ Error for step: {e}")
        return ""



def generate_and_update_narratives(json_path: str):
    with open(json_path, "r", encoding="utf-8") as f:
        sop_data = json.load(f)

    steps = sop_data.get("steps", [])

    for step in steps:
        step_no = step.get("step_no")
        step_text = step.get("text", "")
        image_descriptions = [
                            img["description"]
                            for img in step.get("images", [])
                            if img.get("description", "").strip() and img["description"].strip().upper() != "NA"
                            ]

        print(f"🔄 Generating narration for Step {step_no}...")
        narration, prompt_tokens, completion_tokens, total_tokens = generate_narrative_for_step(step_text, image_descriptions)
        input_token_list.append(prompt_tokens)
        output_token_list.append(completion_tokens)
        total_token_list.append(total_tokens)
        step["narration"] = narration

    # Overwrite the same JSON file with updated data
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(sop_data, f, indent=2)

    print(f"✅ Narrations merged and saved in-place to: {json_path}")
    return input_token_list, output_token_list, total_token_list

# === Example usage ===
if __name__ == "__main__":
    input_token_list, output_token_list, total_token_list = generate_and_update_narratives(
        json_path=r"sop_outputs\DOC_UPLOAD_SOP\DOC_UPLOAD_SOP_structured.json"
    )
    average_input_token = sum(input_token_list) / len(input_token_list) if input_token_list else 0
    average_output_token = sum(output_token_list) / len(output_token_list) if output_token_list else 0
    average_total_token = sum(total_token_list) / len(total_token_list) if total_token_list else 0
    print('average input tokens : ', int(average_input_token))
    print('average output tokens : ', int(average_output_token))
    print('average total tokens : ', int(average_total_token))


'''
DOC UPLOAD SOP
average input tokens :  1043
average output tokens :  199
average total tokens :  1242
'''