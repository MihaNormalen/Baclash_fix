# Backlash Compensation Scripts for FluidNC

A suite of Python scripts designed to automatically calculate and apply compensation for mechanical backlash (slop/deadband) in motion control systems, specifically tailored for G-code used with **FluidNC** or similar controllers. This tool ensures greater precision by eliminating movement inconsistencies caused by gear train or screw wear.

---

## ✨ Features

* **Precise Compensation:** Calculates and inserts necessary motion offsets (`G0` moves) to physically engage the drivetrain and eliminate mechanical play.
* **Targeted Axes:** Supports independent compensation for X and Y axes.
* **Safety Integration:** Inserts compensation moves with a defined safe feedrate (`F200` default) and includes safety checks to prevent negative coordinates (Soft Limit Alarms).
* **Threshold Filtering:** Ignores very small movements (below $0.05$ mm default) to filter out noise and avoid unnecessary compensation moves.
* **Variable Backlash Support:** The advanced script (`variable_backlash.py`) allows for dynamic backlash compensation that changes linearly across the X-axis.

## 🛠️ Prerequisites

To run this script, you need:

* **Python 3.x**
* No external libraries are required (uses standard `re` and `argparse`).

## 🚀 Installation and Setup

1.  Clone the repository to your local machine:
    ```bash
    git clone [https://github.com/MihaNormalen/Baclash_fix.git](https://github.com/MihaNormalen/Baclash_fix.git)
    cd Baclash_fix
    ```
    *(Opomba: Pot je popravljena iz 'YourRepoName' v 'Baclash_fix'.)*
2.  Ensure the `backlash_fix.py` script is executable (optional, but good practice):
    ```bash
    chmod +x backlash_fix.py
    ```

---

## 📐 Usage: Fixed Backlash Compensation (`backlash_fix.py`)

The script `backlash_fix.py` applies a single, constant backlash value for each axis.

### Command Line Syntax (Fixed Mode)

```bash
python backlash_fix.py <INPUT_FILE> [OUTPUT_FILE] [--bx <VALUE>] [--by <VALUE>]
