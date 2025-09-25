# Agent Specification (Simplified Version)

This version defines the minimal rules for agents.  
Focus: basic attributes, type assignment, rare type switching, and payoff logic based on area.  

---

## Core Attributes
- **ID**: unique identifier.  
- **Type**: one of the main categories (see below).  
- **Gender**: male or female (label only, no effect yet).  
- **Smoker**: yes or no (label only, no effect yet).  
- **Position**: coordinates in the environment.  
- **Payoff**: reward value determined by type and current zone.  

---

## Agent Types
1. **Dancer**  
   - Gains payoff when in the dancefloor area.  
   - Payoff is reduced outside the dancefloor.  

2. **Drinker**  
   - Gains payoff when in the bar area.  
   - Payoff is reduced outside the bar.  

3. **Wallflower**  
   - Gains payoff when at the edges of the dancefloor or corridors.  
   - Payoff is reduced elsewhere.  

---

## Type Switching
- Agents normally keep their initial type.  
- Rarely, an agent switches type at random intervals.  
- After switching, the payoff logic changes to match the new type.  

---

## Payoff Logic
- At each time step, agents receive payoff based on:  
  - Their current type.  
  - The area they are located in.  
- Moving agents receive no payoff until they reach a valid area.  
