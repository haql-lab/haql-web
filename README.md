# haql-web — No-Code Reservoir Simulation

Web interface for [haql](https://github.com/haql-lab/haql), the physics-informed neural network reservoir simulator. Adjust porosity, permeability, well rates — no Python or C++ required.

## Quick Start

```bash
# Install
pip install streamlit plotly pandas numpy

# Run
HAQL_BIN=~/Desktop/haql/build/src/haql-rs streamlit run app.py
```

Opens at `http://localhost:8501`.

## Features

- **Sidebar controls**: porosity, permeability, initial pressure, well targets, grid resolution
- **Pressure field heatmap**: full 2D pressure distribution from PINN prediction
- **Gas saturation heatmap**: Sg distribution with well locations
- **Well results table**: injector/producer pressures and saturation
- **Raw output**: expandable terminal log

## Architecture

```
┌─────────────┐    ┌──────────┐    ┌───────────┐
│  Streamlit   │───▶│ haql-rs  │───▶│ field.csv │
│  (app.py)   │    │ subproc  │    │  N×N grid │
└─────────────┘    └──────────┘    └───────────┘
       │                                  │
       └──────────▶ plotly heatmap ◀──────┘
```

## Requirements

- haql-rs compiled (C++20)
- Python 3.10+
- streamlit, plotly, pandas, numpy

## Repository

```
haql-lab/haql-web
```

## License

MIT. See [LICENSE](LICENSE).
