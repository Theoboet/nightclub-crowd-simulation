# Contributing to Nightclub Crowd Simulation

Thank you for your interest in contributing! This document provides guidelines for contributing to this project.

## How to Contribute

### Reporting Bugs

If you find a bug, please open an issue with:
- Clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Your environment (Python version, OS, dependencies)
- Relevant code snippets or error messages

### Suggesting Enhancements

Enhancement suggestions are welcome! Please open an issue describing:
- The enhancement goal
- Why it would be useful
- Potential implementation approach
- Any references or related work

### Pull Requests

1. **Fork the repository** and create a new branch from `main`
2. **Make your changes** with clear, descriptive commits
3. **Test your changes** thoroughly
4. **Update documentation** if needed
5. **Submit a pull request** with a clear description

### Code Style

- Follow PEP 8 style guidelines
- Use descriptive variable names
- Add docstrings to functions and classes
- Include type hints where appropriate
- Keep functions focused and modular

Example:
```python
def compute_force_vector(agent: Agent, neighbors: List[Agent]) -> np.ndarray:
    """Compute the total force acting on an agent.

    Args:
        agent: The agent to compute forces for
        neighbors: List of nearby agents

    Returns:
        Force vector as numpy array [fx, fy]
    """
    # Implementation
    pass
```

### Testing

- Add tests for new features
- Ensure existing tests pass
- Verify simulation still runs correctly
- Check that analysis scripts produce expected outputs

### Documentation

- Update README.md if adding features
- Add docstrings to new code
- Update relevant files in `docs/` folder
- Include usage examples

## Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/nightclub-crowd-simulation.git
cd nightclub-crowd-simulation

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run simulation to verify setup
python force_simulation.py
```

## Project Areas for Contribution

### High Priority
- Performance optimization (spatial hashing, GPU acceleration)
- Additional force components (social attraction, obstacle avoidance)
- Improved visualization (interactive plots, 3D rendering)
- Unit tests and integration tests

### Research & Analysis
- Machine learning applications (see `docs/project_ideas.md`)
- Advanced fluid dynamics analysis
- Phase transition studies
- Network analysis of agent interactions

### Documentation
- Tutorial notebooks (Jupyter)
- Video demonstrations
- Architecture diagrams
- API documentation (Sphinx)

### New Features
- Multi-level environments
- Dynamic zone capacities
- Different venue types (concerts, malls, etc.)
- Parameter optimization tools

## Commit Message Guidelines

Use clear, descriptive commit messages:

```
Add feature: Brief description

Longer explanation of what changed and why.

- Bullet points for multiple changes
- Reference issues: Fixes #123
```

Types of commits:
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `refactor:` Code refactoring
- `test:` Adding tests
- `perf:` Performance improvements

## Questions?

Feel free to open an issue for questions or discussions!

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
