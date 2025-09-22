# Graph Partitioning: Heuristic and Evolutionary Approaches

This repository contains a comprehensive project on the **Bipartite Graph Partitioning Problem**. It implements and compares two distinct algorithmic approaches: a classic heuristic algorithm and a meta-heuristic evolutionary algorithm, designed to find high-quality solutions for large-scale graphs.

## The Problem

The Bipartite Graph Partitioning Problem involves dividing the vertices of a graph into two equal-sized partitions such that the number of edges connecting vertices in different partitions (the "cut size") is minimized. This problem is a fundamental challenge in computer science with applications in fields like **VLSI circuit design**, **load balancing in parallel computing**, and **network optimization**.

## Project Components

This project is structured into three main components:

1.  **`fm.py`**: An implementation of the **Fiduccia-Mattheyses (FM) algorithm**, a traditional local search heuristic. The FM algorithm iteratively refines a solution by moving vertices between partitions to reduce the cut size. This implementation includes an efficient data structure for tracking and updating vertex gains.

2.  **`genetic.py`**: An implementation of a **Genetic Local Search (GLS)** algorithm, a meta-heuristic approach that combines the principles of evolutionary computation with local search. It maintains a population of solutions, uses genetic operators (like crossover) to generate new solutions, and applies the FM algorithm to "fix" or optimize these new solutions. This approach is designed to overcome the local optima traps that the traditional FM algorithm can fall into.

3.  **`results.py`**: A data analysis and visualization script that compares the performance of the implemented algorithms. It runs multiple trials, collects metrics like **cut size** and **runtime**, and generates informative plots to demonstrate the trade-off between solution quality and computational cost for different algorithmic configurations.

## How to Run

To run this project and reproduce the results, follow these steps:

1.  **Prerequisites**: Ensure you have **Python 3.x** installed. It is highly recommended to use a **virtual environment** to manage dependencies.

    a. **Create a virtual environment**:
    ```sh
    python -m venv venv
    ```

    b. **Activate the virtual environment**:
    * On macOS and Linux:
        ```sh
        source venv/bin/activate
        ```
    * On Windows:
        ```sh
        .\venv\Scripts\activate
        ```

    c. **Install the required libraries**:
    ```sh
    pip install -r requirements.txt
    ```

2.  **Graph Data**: Place your graph data file (e.g., `Graph500.txt`) in the root directory of the project. The `load_vertices_data` function in `fm.py` is configured to parse this specific file format.

3.  **Execution**: Run the main analysis script from your terminal:
    ```sh
    python results.py
    ```
    This script will automatically generate new results and save them to `data/algorithm_results.csv`, and produce a plot named `algorithm_comparison_plots.png`. If the CSV file already exists, it will load the pre-computed results to save time.
    

## Results & Analysis

The `results.py` script generates plots and summary statistics to showcase the performance of each method. The primary goal is to demonstrate that while the FM algorithm is fast, the GLS approach often finds significantly better solutions (lower cut size) at the cost of increased computation time, highlighting the classic trade-off between **solution quality** and **runtime efficiency**.

