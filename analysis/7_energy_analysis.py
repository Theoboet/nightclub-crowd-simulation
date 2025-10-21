"""Step 7: Compute and analyze system energy (kinetic, potential, interaction).

This script computes the total energy of the crowd system over time,
breaking it down into kinetic energy (movement), potential energy (dissatisfaction),
and interaction energy (repulsion forces).
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pickle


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


def compute_kinetic_energy(agent_data):
    """Calculate total kinetic energy.

    Args:
        agent_data: List of agent states at one timestep

    Returns:
        float: Total kinetic energy
    """
    KE = 0.0
    for agent in agent_data:
        vx, vy = agent['vx'], agent['vy']
        speed_squared = vx**2 + vy**2
        KE += 0.5 * speed_squared  # Assume mass = 1

    return KE


def compute_potential_energy(agent_data, environment):
    """Calculate total potential energy from dissatisfaction.

    Args:
        agent_data: List of agent states at one timestep
        environment: Environment object for zone checking

    Returns:
        float: Total potential energy
    """
    from agents import AgentType

    PE = 0.0
    max_payoff = 10.0

    for agent in agent_data:
        x, y = agent['x'], agent['y']
        agent_type = agent['type']

        # Calculate payoff for this agent
        zone = environment.get_zone_by_point(x, y)

        if zone is None:
            payoff = 0.0
        else:
            zone_role = zone.role

            # Simplified payoff logic
            if agent_type == 'dancer':
                if zone_role == 'dance':
                    payoff = 10.0
                elif zone_role == 'dj':
                    payoff = 8.0
                else:
                    payoff = 2.0
            elif agent_type == 'drinker':
                if zone_role == 'bar':
                    payoff = 10.0
                elif zone_role == 'dance':
                    payoff = 6.0
                else:
                    payoff = 1.0
            elif agent_type == 'wallflower':
                if zone_role in ['smoking', 'bathroom']:
                    payoff = 8.0
                else:
                    payoff = 4.0
            else:
                payoff = 0.0

        # Potential energy = dissatisfaction
        PE += (max_payoff - payoff)

    return PE


def compute_interaction_energy(agent_data, d_safe=1.5, k=5.0):
    """Calculate interaction energy from repulsion forces.

    Args:
        agent_data: List of agent states at one timestep
        d_safe: Safe distance threshold
        k: Repulsion strength constant

    Returns:
        float: Total interaction energy
    """
    IE = 0.0

    # Check all pairs of agents
    for i, agent1 in enumerate(agent_data):
        x1, y1 = agent1['x'], agent1['y']

        for agent2 in agent_data[i+1:]:
            x2, y2 = agent2['x'], agent2['y']
            distance = np.sqrt((x2-x1)**2 + (y2-y1)**2)

            # If too close, they repel (stores energy)
            if distance < d_safe:
                IE += 0.5 * k * (d_safe - distance)**2

    return IE


def compute_all_energies(data):
    """Compute energies for all timesteps.

    Args:
        data: Simulation data

    Returns:
        dict: Energy data
    """
    print("="*60)
    print("COMPUTING ENERGY COMPONENTS")
    print("="*60)
    print()

    from environment import Environment

    # Create environment for zone checking
    environment = Environment()

    print(f"Processing {len(data['timestamps'])} timesteps...")
    print()

    KE_history = []
    PE_history = []
    IE_history = []
    Total_E_history = []

    # Process each timestep
    for idx, (t, agent_data) in enumerate(zip(data['timestamps'], data['agent_data'])):
        KE = compute_kinetic_energy(agent_data)
        PE = compute_potential_energy(agent_data, environment)
        IE = compute_interaction_energy(agent_data)
        Total_E = KE + PE + IE

        KE_history.append(KE)
        PE_history.append(PE)
        IE_history.append(IE)
        Total_E_history.append(Total_E)

        if (idx + 1) % 100 == 0:
            print(f"Processed {idx+1}/{len(data['timestamps'])} timesteps")

    print()
    print(f"Energy computation complete!")
    print()

    # Analyze energies
    analyze_energies(KE_history, PE_history, IE_history, Total_E_history, data['timestamps'])

    # Package results
    result = {
        'kinetic_energy': np.array(KE_history),
        'potential_energy': np.array(PE_history),
        'interaction_energy': np.array(IE_history),
        'total_energy': np.array(Total_E_history),
        'timestamps': data['timestamps'],
        'metadata': data['metadata']
    }

    return result


def analyze_energies(KE_history, PE_history, IE_history, Total_E_history, timestamps):
    """Analyze energy evolution.

    Args:
        KE_history: Kinetic energy over time
        PE_history: Potential energy over time
        IE_history: Interaction energy over time
        Total_E_history: Total energy over time
        timestamps: Time values
    """
    print("="*60)
    print("ENERGY ANALYSIS")
    print("="*60)
    print()

    KE_array = np.array(KE_history)
    PE_array = np.array(PE_history)
    IE_array = np.array(IE_history)
    Total_E_array = np.array(Total_E_history)

    print("Initial Energy (t=0):")
    print(f"  Kinetic Energy:     {KE_array[0]:.2f}")
    print(f"  Potential Energy:   {PE_array[0]:.2f}")
    print(f"  Interaction Energy: {IE_array[0]:.2f}")
    print(f"  Total Energy:       {Total_E_array[0]:.2f}")
    print()

    print("Final Energy (t={:.1f}s):".format(timestamps[-1]))
    print(f"  Kinetic Energy:     {KE_array[-1]:.2f}")
    print(f"  Potential Energy:   {PE_array[-1]:.2f}")
    print(f"  Interaction Energy: {IE_array[-1]:.2f}")
    print(f"  Total Energy:       {Total_E_array[-1]:.2f}")
    print()

    print("Energy Changes:")
    ke_pct = (KE_array[-1]/KE_array[0] - 1)*100 if KE_array[0] > 0 else 0
    pe_pct = (PE_array[-1]/PE_array[0] - 1)*100 if PE_array[0] > 0 else 0
    ie_pct = (IE_array[-1]/IE_array[0] - 1)*100 if IE_array[0] > 0 else 0
    total_pct = (Total_E_array[-1]/Total_E_array[0] - 1)*100 if Total_E_array[0] > 0 else 0
    print(f"  Delta KE:  {KE_array[-1] - KE_array[0]:+.2f} ({ke_pct:+.1f}%)")
    print(f"  Delta PE:  {PE_array[-1] - PE_array[0]:+.2f} ({pe_pct:+.1f}%)")
    print(f"  Delta IE:  {IE_array[-1] - IE_array[0]:+.2f} ({ie_pct:+.1f}%)")
    print(f"  Delta E_total: {Total_E_array[-1] - Total_E_array[0]:+.2f} ({total_pct:+.1f}%)")
    print()

    # Energy composition
    print("Energy Composition (Final):")
    total_final = Total_E_array[-1]
    print(f"  Kinetic:     {KE_array[-1]/total_final*100:.1f}%")
    print(f"  Potential:   {PE_array[-1]/total_final*100:.1f}%")
    print(f"  Interaction: {IE_array[-1]/total_final*100:.1f}%")
    print()

    # Check energy minimization
    if Total_E_array[-1] < Total_E_array[0]:
        print("Energy Minimization: YES")
        print("  System evolves toward lower-energy equilibrium state")
    else:
        print("Energy Minimization: NO")
        print("  Energy increased (system driven/non-equilibrium)")
    print()


def save_energy_data(energy_data, filename='energy_data.pkl'):
    """Save energy data to file.

    Args:
        energy_data: Energy data
        filename: Output filename
    """
    output_path = os.path.join('results', filename)

    print(f"Saving energy data to {output_path}...")
    with open(output_path, 'wb') as f:
        pickle.dump(energy_data, f)

    file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"Energy data saved successfully!")
    print(f"File size: {file_size_mb:.2f} MB")
    print()


if __name__ == "__main__":
    # Load simulation data
    data = load_data('simulation_data.pkl')

    # Compute energies
    energy_data = compute_all_energies(data)

    # Save results
    save_energy_data(energy_data, 'energy_data.pkl')

    print("="*60)
    print("ENERGY ANALYSIS COMPLETE")
    print("="*60)
    print()
    print("Next steps:")
    print("  - Run 'python analysis/8_entropy_analysis.py' to compute entropy")
    print("  - Or run 'python analysis/visualize.py' to visualize energy evolution")
    print()
