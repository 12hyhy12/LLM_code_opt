import sys
import yaml

def load_suggestions(md_file):
    with open(md_file, "r", encoding="utf-8") as f:
        return f.read().strip()

def update_config(config_file, suggestions):
    with open(config_file, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    # Ensure the prompt section exists
    if "prompt" not in config:
        config["prompt"] = {}

    # Preserve the existing system_message and append suggestions
    original_message = config["prompt"].get("system_message", "").strip()
    combined_message = f'{original_message}\n\n### Additional Suggestions:\n{suggestions}'

    config["prompt"]["system_message"] = combined_message

    with open(config_file, "w", encoding="utf-8") as f:
        yaml.safe_dump(config, f, sort_keys=False, allow_unicode=True)

    print("config.yaml updated successfully.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python addconfig.py <config.yaml>")
        sys.exit(1)
    config_path = sys.argv[1]
    suggestions = load_suggestions("report.md")
    update_config(config_path, suggestions)
