from openai import OpenAI
import argparse
import os

# client setup, replace it with your own api key
client = OpenAI(
    api_key="",
    base_url=""  
)


def read_file(filepath):
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()


def ask_deepseek(messages):
    response = client.chat.completions.create(
        model="deepseek-reasoner",
        messages=messages,
        temperature=0.3,
    )
    return response.choices[0].message.content


def save_output(text, filename):
    with open(filename, "w") as f:
        f.write(text)
    print(f"\n Output saved to: {filename}")


def main():
    parser = argparse.ArgumentParser(description=" code optimization")
    parser.add_argument("--program", "-p", required=True, help="Path to program file")
    parser.add_argument("--metrics", "-m", required=True, help="Path to metric.csv file")
    parser.add_argument("--log", "-l", help="Optional runtime log file")
    parser.add_argument("--output", "-o", default="report.md", help="Save result here")
    args = parser.parse_args()

    program_code = read_file(args.program)
    metric_data = read_file(args.metrics)
    log_data = read_file(args.log) if args.log else None

    # ---------------- Conversation History ----------------
    messages = [
        {
            "role": "system",
            "content": "You are an expert in code optimization, identify bottlenecks, prune inefficiencies."
        },
        {
            "role": "user",
            "content": f"Here is the source program. Analyze for optimizations:\n\n{program_code}\n\n" 
                        "Analyze the uploaded program inside the EVOLVE-BLOCK and suggest performance improvements."
        }
    ]

    print("\n Requesting initial analysis...")
    response1 = ask_deepseek(messages)
    #print("\n Initial Response:\n", response1)
    messages.append({"role": "assistant", "content": response1})


    # ------- Add metric.csv -------
    messages.append({
        "role": "user",
        "content": f"Here are performance metrics (metric.csv):\n\n{metric_data}\n\n"
                   "Now, based on previous suggestions and CSV metrics, provide updated suggestions. For every suggestion, only explain briefly what to change"
    })

    print("\n Analyzing with metrics...")
    response2 = ask_deepseek(messages)
    #print("\n Pruning Suggestions:\n", response2)

    save_output(response2, args.output)


if __name__ == "__main__":
    main()
