"""Step 9: Compute temperature and test Boltzmann distribution.

This script computes the "temperature" of the crowd (average kinetic energy)
and tests whether agent energies follow a Boltzmann distribution.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pickle
from scipy import stats


def load_data(filename='simulation_data.pkl'):
    """Load simulation data from file.

    Args:
        filename: Input filename

    Returns:
        dict: Simulation data
    """
    filepath = os.path.join('results', filename)
    print(f"Loading data from {filepath}...")

    with open(filepath, 'rb') as f:
        data = pickle.load(f)

    print(f"Data loaded: {len(data['timestamps'])} timesteps")
    print()

    return data


def compute_temperature(agent_data):
    """Calculate crowd temperature (average kinetic energy per agent).

    Args:
        agent_data: List of agent states at one timestep

    Returns:
        float: Temperature
    """
    total_KE = 0.0

    for agent in agent_data:
        vx, vy = agent['vx'], agent['vy']
        speed_squared = vx**2 + vy**2
        total_KE += 0.5 * speed_squared

    # Temperature = average KE per agent
    if len(agent_data) > 0:
        T = total_KE / len(agent_data)
    else:
        T = 0.0

    return T


def compute_all_temperatures(data):
    """Compute temperature for all timesteps.

    Args:
        data: Simulation data

    Returns:
        dict: Temperature data
    """
    print("="*60)
    print("COMPUTING TEMPERATURE")
    print("="*60)
    print()

    print(f"Processing {len(data['timestamps'])} timesteps...")
    print()

    temperature_history = []

    # Process each timestep
    for idx, (t, agent_data) in enumerate(zip(data['timestamps'], data['agent_data'])):
        T = compute_temperature(agent_data)
        temperature_history.append(T)

        if (idx + 1) % 100 == 0:
            print(f"Processed {idx+1}/{len(data['timestamps'])} timesteps")

    print()
    print(f"Temperature computation complete!")
    print()

    # Analyze temperature
    analyze_temperature(temperature_history, data['timestamps'])

    # Test Boltzmann distribution at equilibrium (final state)
    test_boltzmann_distribution(data['agent_data'][-1], temperature_history[-1])

    # Package results
    result = {
        'temperature': np.array(temperature_history),
        'timestamps': data['timestamps'],
        'metadata': data['metadata']
    }

    return result


def analyze_temperature(temperature_history, timestamps):
    """Analyze temperature evolution.

    Args:
        temperature_history: Temperature over time
        timestamps: Time values
    """
    print("="*60)
    print("TEMPERATURE ANALYSIS")
    print("="*60)
    print()

    T_array = np.array(temperature_history)

    print("Temperature Statistics:")
    print(f"  Initial:  {T_array[0]:.4f}")
    print(f"  Final:    {T_array[-1]:.4f}")
    print(f"  Change:   {T_array[-1] - T_array[0]:+.4f} ({(T_array[-1]/T_array[0] - 1)*100:+.1f}%)")
    print(f"  Mean:     {np.mean(T_array):.4f}")
    print(f"  Max:      {np.max(T_array):.4f}")
    print(f"  Min:      {np.min(T_array):.4f}")
    print(f"  Std Dev:  {np.std(T_array):.4f}")
    print()

    # Cooling analysis
    if T_array[-1] < T_array[0]:
        cooling_percent = (1 - T_array[-1]/T_array[0]) * 100
        print(f"Cooling Behavior: YES")
        print(f"  Temperature decreased by {cooling_percent:.1f}%")
        print(f"  -> Crowd \"cools down\" as agents settle into equilibrium")
    elif T_array[-1] > T_array[0]:
        heating_percent = (T_array[-1]/T_array[0] - 1) * 100
        print(f"Cooling Behavior: NO (Heating)")
        print(f"  Temperature increased by {heating_percent:.1f}%")
        print(f"  -> System is driven/agitated")
    else:
        print(f"Cooling Behavior: CONSTANT")
        print(f"  Temperature stable (equilibrium from start)")
    print()

    # Find temperature spikes (sudden increases)
    # These might correspond to type switching events
    T_diff = np.diff(T_array)
    spike_threshold = 2 * np.std(T_diff)
    num_spikes = np.sum(np.abs(T_diff) > spike_threshold)

    print(f"Temperature Fluctuations:")
    print(f"  Detected spikes: {num_spikes}")
    print(f"  (Sudden changes > {spike_threshold:.4f})")
    if num_spikes > 0:
        print(f"  -> Likely caused by agent type switching (sudden movement)")
    print()


def test_boltzmann_distribution(agent_data, T):
    """Test if agent speed distribution matches Boltzmann distribution.

    Args:
        agent_data: List of agent states at one timestep
        T: Temperature at this timestep
    """
    print("="*60)
    print("BOLTZMANN DISTRIBUTION TEST")
    print("="*60)
    print()

    # Extract speeds
    speeds = []
    for agent in agent_data:
        vx, vy = agent['vx'], agent['vy']
        speed = np.sqrt(vx**2 + vy**2)
        speeds.append(speed)

    speeds = np.array(speeds)
    energies = 0.5 * speeds**2  # KE = 0.5 * v²

    # Remove zero energies
    energies_nonzero = energies[energies > 0]

    if len(energies_nonzero) == 0:
        print("All agents stationary - cannot test Boltzmann distribution")
        return

    print(f"Testing {len(energies_nonzero)} agents with non-zero energy")
    print(f"Temperature T = {T:.4f}")
    print()

    # Theoretical Boltzmann distribution
    # P(E) ∝ exp(-E/T)

    # Fit exponential to data
    # For Boltzmann: mean energy = T
    empirical_mean_E = np.mean(energies_nonzero)

    print("Energy Distribution:")
    print(f"  Empirical mean energy: {empirical_mean_E:.4f}")
    print(f"  Expected (T):          {T:.4f}")
    print(f"  Ratio:                 {empirical_mean_E/T if T > 0 else 0:.3f}")
    print()

    # Kolmogorov-Smirnov test
    # Test if data follows exponential distribution with rate = 1/T
    if T > 0:
        # Generate CDF from empirical data
        sorted_energies = np.sort(energies_nonzero)

        # Theoretical CDF: F(E) = 1 - exp(-E/T)
        theoretical_cdf = 1 - np.exp(-sorted_energies / T)

        # Empirical CDF
        empirical_cdf = np.arange(1, len(sorted_energies)+1) / len(sorted_energies)

        # KS statistic
        ks_stat = np.max(np.abs(theoretical_cdf - empirical_cdf))

        # Critical value for p=0.05
        n = len(sorted_energies)
        critical_value = 1.36 / np.sqrt(n)

        print("Kolmogorov-Smirnov Test:")
        print(f"  KS statistic:   {ks_stat:.4f}")
        print(f"  Critical value: {critical_value:.4f} (p=0.05)")

        if ks_stat < critical_value:
            print(f"  Result: ACCEPT Boltzmann distribution")
            print(f"  -> Agent energies follow thermal equilibrium distribution!")
        else:
            print(f"  Result: REJECT Boltzmann distribution")
            print(f"  -> Crowd dynamics differ from thermal equilibrium")
    else:
        print("Temperature is zero - all agents stationary")

    print()

    # Distribution percentiles
    print("Energy Percentiles:")
    for p in [25, 50, 75, 90, 95]:
        empirical_val = np.percentile(energies_nonzero, p)
        if T > 0:
            theoretical_val = -T * np.log(1 - p/100)
        else:
            theoretical_val = 0

        print(f"  {p}th: Empirical={empirical_val:.4f}, Theoretical={theoretical_val:.4f}")
    print()


def save_temperature_data(temperature_data, filename='temperature_data.pkl'):
    """Save temperature data to file.

    Args:
        temperature_data: Temperature data
        filename: Output filename
    """
    output_path = os.path.join('results', filename)

    print(f"Saving temperature data to {output_path}...")
    with open(output_path, 'wb') as f:
        pickle.dump(temperature_data, f)

    file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"Temperature data saved successfully!")
    print(f"File size: {file_size_mb:.2f} MB")
    print()


if __name__ == "__main__":
    # Load simulation data
    data = load_data('simulation_data.pkl')

    # Compute temperatures
    temperature_data = compute_all_temperatures(data)

    # Save results
    save_temperature_data(temperature_data, 'temperature_data.pkl')

    print("="*60)
    print("TEMPERATURE ANALYSIS COMPLETE")
    print("="*60)
    print()
    print("Next steps:")
    print("  - Run 'python analysis/visualize.py' to visualize all thermodynamic quantities")
    print()
