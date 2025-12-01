## Installation

```shell
pip install -r requirements.txt
```

To use ncu_report, update the path inside collector.py to point to:

/path/to/nsight-compute/*/extras/python/

## Running the Code

### Step 1: Set your OpenAI credentials

Edit the OpenAI API key and base URL in dp_plan.py.

### Step 2: Run the full pipeline

```shell
python generate_config.py "command to run your program" -c config.yaml -p your_program_source_file
```

### Step-by-Step Workflow

#### 1. Collect metrics

Run your program with Nsight Compute and save metrics to metric.csv:

```shell
python collector.py "command to run your program"
```

#### 2. Generate optimization suggestions

Load your program and the collected metrics into the LLM. Suggestions are saved to report.md:

```shell
python dp_plan.py -p render.cu -m metric.csv -o report.md
```

- `-p`: source code.
- `-m`: profiling data.
- `-o`: suggestions from LLM.

#### 3. Add suggestions to the config

Copy the LLM suggestions into the system message field in config.yaml.
Confirm that the OpenAI API key and base URL are set correctly.

```shell
python addconfig.py config.yaml
```


## Results

An example of the generated config file is in the example/ directory.

## Acknowledgments

Our work is largely based on the implementation of **[openevolve](https://github.com/algorithmicsuperintelligence/openevolve)**, providing an agent to support optimization suggestions pruning.



