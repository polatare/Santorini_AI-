# Santorini AI

Santorini AI is a Python implementation of the Santorini board game with a 3D graphical interface and AI players. The AI includes Minimax and Alpha-Beta search with two evaluation heuristics. The project also contains experiments for comparing the search algorithms and heuristics.

## Requirements

- Python 3.13
- Panda3D 1.10.16
- Matplotlib 3.11.2

Matplotlib is used to generate graphs from the experiment results.

## Installation

### 1. Download the project

Download and extract the project, then open a terminal in the project folder that contains `main.py`.

### 2. Create a virtual environment

On Windows, run:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
```

On macOS or Linux, run:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
```

### 3. Install the required libraries

With the virtual environment activated, run:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run the game

Start the 3D game with:

```bash
python main.py
```

## Run the experiments

Run all experiments with:

```bash
python -m experiments.run_experiments
```

To run only selected experiments, provide their letters. For example:

```bash
python -m experiments.run_experiments --only A C
```

The available experiments are:

- **A:** Minimax and Alpha-Beta comparison
- **B:** Search depth comparison
- **C:** Alpha-Beta move ordering comparison
- **D:** Heuristic comparison
- **E:** Matches between the two heuristics

Experiment results are saved as CSV files in `experiments/results/`.

## Generate experiment graphs

After running the experiments, generate the graphs with:

```bash
python -m experiments.plot_results
```

The generated graphs are saved in `experiments/results/plots/`.
