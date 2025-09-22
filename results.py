import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import time
import os
from typing import List, Tuple
import numpy as np

# Assuming the user has these files
from fm import load_vertices_data, fiduccia_mattheyses
from genetic import GLS, Individual

# Constants
N_ITERATIONS = 5
RESULTS_FILE = "data/algorithm_results.csv"

def run_algorithm_comparison(vertices_data, n_iterations: int = 5) -> pd.DataFrame:
    """
    Run all algorithms and return results as a pandas DataFrame.
    
    Args:
        vertices_data: Graph data for algorithms
        n_iterations: Number of iterations to run each algorithm
        
    Returns:
        DataFrame with columns: method, iteration, cut_size, runtime
    """
    results = []
    
    print("Running algorithm comparison...")
    
    # Run Fiduccia-Mattheyses
    print(f"Running Fiduccia-Mattheyses ({n_iterations} iterations)...")
    for i in range(n_iterations):
        start_time = time.perf_counter()
        initial_solution = Individual(string_length=len(vertices_data))
        cut_size, solution, n_passes = fiduccia_mattheyses(initial_solution.string, vertices_data)
        runtime = time.perf_counter() - start_time
        
        results.append({
            'method': 'Fiduccia-Mattheyses',
            'iteration': i + 1,
            'cut_size': cut_size,
            'runtime': runtime
        })
    
    # Run Genetic Algorithm (GLS1)
    print(f"Running Genetic Algorithm GLS1 ({n_iterations} iterations)...")
    for i in range(n_iterations):
        start_time = time.perf_counter()
        gls = GLS(vertices_data, 1000, 50, 10)
        gls.run()
        cut_size, solution = gls.best_solution
        runtime = time.perf_counter() - start_time
        
        results.append({
            'method': 'GLS1 (pop=1000, gen=50)',
            'iteration': i + 1,
            'cut_size': cut_size,
            'runtime': runtime
        })
    
    # Run Genetic Algorithm (GLS2) with different parameters
    print(f"Running Genetic Algorithm GLS2 ({n_iterations} iterations)...")
    for i in range(n_iterations):
        start_time = time.perf_counter()
        gls = GLS(vertices_data, 1000, 50, 10)
        gls.run()
        cut_size, solution = gls.best_solution
        runtime = time.perf_counter() - start_time
        
        results.append({
            'method': 'GLS2 (pop=500, gen=100)',
            'iteration': i + 1,
            'cut_size': cut_size,
            'runtime': runtime
        })
    
    return pd.DataFrame(results)





def analyze_and_plot_results(df: pd.DataFrame, save_plots: bool = True) -> None:
    """
    Analyze results and create visualizations.
    
    Args:
        df: DataFrame with algorithm results
        save_plots: Whether to save plots to files
    """
    print("\n" + "="*60)
    print("ALGORITHM PERFORMANCE ANALYSIS")
    print("="*60)
    
    # Summary statistics
    summary_stats = df.groupby('method').agg({
        'cut_size': ['min', 'max', 'mean', 'std'],
        'runtime': ['min', 'max', 'mean', 'std']
    }).round(4)
    
    print("\nSUMMARY STATISTICS:")
    print("-" * 40)
    print(summary_stats)
    
    # Best solutions
    print("\nBEST SOLUTIONS:")
    print("-" * 40)
    best_solutions = df.loc[df.groupby('method')['cut_size'].idxmin()]
    for _, row in best_solutions.iterrows():
        print(f"{row['method']}: Cut Size = {row['cut_size']} (Runtime: {row['runtime']:.4f}s)")
    
    # Create visualizations
    plt.style.use('seaborn-v0_8')
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # Plot 1: Cut Size Distribution (Violin Plot)
    sns.violinplot(data=df, x='method', y='cut_size', ax=axes[0, 0])
    axes[0, 0].set_title('Distribution of Cut Sizes', fontsize=14, fontweight='bold')
    axes[0, 0].set_ylabel('Cut Size')
    axes[0, 0].set_xlabel('Method')
    axes[0, 0].tick_params(axis='x', rotation=45)
    axes[0, 0].grid(axis='y', linestyle='--', alpha=0.7)
    
    # Plot 2: Runtime Distribution (Violin Plot)
    sns.violinplot(data=df, x='method', y='runtime', ax=axes[0, 1])
    axes[0, 1].set_title('Distribution of Runtimes', fontsize=14, fontweight='bold')
    axes[0, 1].set_ylabel('Runtime (seconds)')
    axes[0, 1].set_xlabel('Method')
    axes[0, 1].tick_params(axis='x', rotation=45)
    axes[0, 1].grid(axis='y', linestyle='--', alpha=0.7)
    
    # Plot 3: Cut Size vs Runtime Scatter
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c']
    methods = df['method'].unique()
    for i, method in enumerate(methods):
        method_data = df[df['method'] == method]
        axes[1, 0].scatter(method_data['runtime'], method_data['cut_size'], 
                          label=method, alpha=0.7, s=60, color=colors[i])
    
    axes[1, 0].set_title('Cut Size vs Runtime Trade-off', fontsize=14, fontweight='bold')
    axes[1, 0].set_xlabel('Runtime (seconds)')
    axes[1, 0].set_ylabel('Cut Size')
    axes[1, 0].legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    axes[1, 0].grid(True, linestyle='--', alpha=0.7)
    
    # Plot 4: Performance Comparison (Box Plot)
    sns.boxplot(data=df, x='method', y='cut_size', ax=axes[1, 1])
    axes[1, 1].set_title('Cut Size Performance Comparison', fontsize=14, fontweight='bold')
    axes[1, 1].set_ylabel('Cut Size')
    axes[1, 1].set_xlabel('Method')
    axes[1, 1].tick_params(axis='x', rotation=45)
    axes[1, 1].grid(axis='y', linestyle='--', alpha=0.7)
    
    plt.tight_layout()
    
    if save_plots:
        plt.savefig('algorithm_comparison_plots.png', dpi=300, bbox_inches='tight')
        print(f"\nPlots saved to 'algorithm_comparison_plots.png'")
    
    plt.show()
    
    # Additional analysis
    print(f"\nADDITIONAL INSIGHTS:")
    print("-" * 40)
    
    # Efficiency analysis (best cut size / runtime)
    efficiency_data = []
    for method in df['method'].unique():
        method_data = df[df['method'] == method]
        avg_cut_size = method_data['cut_size'].mean()
        avg_runtime = method_data['runtime'].mean()
        efficiency = avg_cut_size / avg_runtime if avg_runtime > 0 else float('inf')
        efficiency_data.append({
            'method': method,
            'avg_cut_size': avg_cut_size,
            'avg_runtime': avg_runtime,
            'efficiency_ratio': efficiency
        })
    
    efficiency_df = pd.DataFrame(efficiency_data)
    print("Average Performance Metrics:")
    print(efficiency_df.round(4))

def load_or_generate_results(vertices_data, results_file: str, n_iterations: int = 5) -> pd.DataFrame:
    """
    Load existing results or generate new ones if file doesn't exist.
    
    Args:
        vertices_data: Graph data for algorithms
        results_file: Path to results CSV file
        n_iterations: Number of iterations to run
        
    Returns:
        DataFrame with results
    """
    if os.path.exists(results_file):
        print(f"Loading existing results from {results_file}...")
        df = pd.read_csv(results_file)
        print(f"Loaded {len(df)} results from file.")
        return df
    else:
        print(f"No existing results found. Generating new results...")
        df = run_algorithm_comparison(vertices_data, n_iterations)
        df.to_csv(results_file, index=False)
        print(f"Results saved to {results_file}")
        return df

def main():
    """Main execution function."""
    print("Algorithm Comparison Tool")
    print("=" * 50)
    
    # Load graph data
    print("Loading graph data...")
    vertices_data = load_vertices_data("Graph500.txt")
    print(f"Loaded graph with {len(vertices_data)} vertices")
    
    # Load or generate results
    results_df = load_or_generate_results(vertices_data, RESULTS_FILE, N_ITERATIONS)
    
    # Analyze and plot results
    analyze_and_plot_results(results_df)
    
    print(f"\nComparison complete! Results stored in {RESULTS_FILE}")

if __name__ == "__main__":
    main()