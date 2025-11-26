# backlash_fix.py - FluidNC Backlash Compensation Script

A Python script designed to automatically calculate and apply compensation for mechanical backlash (slop/deadband) in motion control systems, specifically tailored for G-code used with **FluidNC** or similar controllers. This tool ensures greater precision by eliminating movement inconsistencies caused by gear train or screw wear.

---

## ✨ Features

* **Precise Compensation:** Calculates and inserts necessary motion offsets (`G0` moves) to physically engage the drivetrain and eliminate mechanical play.
* **Targeted Axes:** Supports independent compensation for X and Y axes.
* **Safety Integration:** Inserts compensation moves with a defined safe feedrate (`F200` default) and includes safety checks to prevent negative coordinates (Soft Limit Alarms).
* **Threshold Filtering:** Ignores very small movements (below $0.05$ mm default) to filter out noise and avoid unnecessary compensation moves.

## 🛠️ Prerequisites

To run this script, you need:

* **Python 3.x**
* No external libraries are required (uses standard `re` and `argparse`).

## 🚀 Installation and Setup

1.  Clone the repository to your local machine:
    ```bash
    git clone [https://github.com/YourUsername/YourRepoName.git](https://github.com/YourUsername/YourRepoName.git)
    cd YourRepoName
    ```
2.  Ensure the `backlash_fix.py` script is executable (optional, but good practice):
    ```bash
    chmod +x backlash_fix.py
    ```

## 📐 Usage

The script is executed from the command line, where you specify the input file and the measured backlash values for each axis.

### Command Line Syntax

```bash
python backlash_fix.py <INPUT_FILE> [OUTPUT_FILE] [--bx <VALUE>] [--by <VALUE>]
python backlash_fix.py raw_cut.gcode fixed_cut.gcode --bx 0.10 --by 0.05

Argument,Description,Default
input,Path to the source G-code file.,N/A
output,"Path for the corrected output G-code file. If omitted, defaults to fixed_<input_file>.",fixed_...
--bx,Backlash magnitude for the X-axis (in mm).,0.5
--by,Backlash magnitude for the Y-axis (in mm).,1.6
