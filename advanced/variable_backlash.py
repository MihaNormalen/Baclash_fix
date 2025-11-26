import re
import argparse

class VariableBacklashFix:
    def __init__(self, bx_start, bx_end, by_start, by_end, max_travel_x, threshold=0.05, safe_feed=200):
        # Backlash magnitude at the START of the X-axis (Left side, X=0)
        self.bx_start = bx_start
        self.by_start = by_start
        
        # Backlash magnitude at the END of the X-axis (Right side, X=max_travel_x)
        self.bx_end = bx_end
        self.by_end = by_end
        
        self.max_travel_x = max_travel_x # Length of your X-axis (e.g., 200mm or 300mm)
        
        self.threshold = threshold
        self.safe_feed = safe_feed
        
        self.current_x = 0.0
        self.current_y = 0.0
        
        self.offset_x = 0.0
        self.offset_y = 0.0
        
        self.dir_x = 0
        self.dir_y = 0

    def get_current_backlash(self, position_x):
        """Calculates backlash based on the current X position (Linear interpolation)"""
        # Prevent division by zero and limit factor between 0 and 1
        if self.max_travel_x <= 0: return self.bx_start, self.by_start
        
        factor = position_x / self.max_travel_x
        if factor < 0: factor = 0
        if factor > 1: factor = 1
        
        # Calculate current required backlash
        # Formula: Start + (Difference * Factor)
        curr_bx = self.bx_start + (self.bx_end - self.bx_start) * factor
        curr_by = self.by_start + (self.by_end - self.by_start) * factor
        
        return curr_bx, curr_by

    def process(self, input_file, output_file):
        with open(input_file, 'r') as f:
            lines = f.readlines()
            
        new_gcode = []
        
        new_gcode.append("; --- Variable Backlash Fix Applied ---")
        new_gcode.append(f"; X Range: {self.bx_start}mm -> {self.bx_end}mm")
        new_gcode.append(f"; Y Range: {self.by_start}mm -> {self.by_end}mm")
        new_gcode.append("G90 ; Absolute")
        new_gcode.append("G21 ; MM")
        
        p_x = re.compile(r'X([-\d\.]+)')
        p_y = re.compile(r'Y([-\d\.]+)')
        p_z = re.compile(r'Z([-\d\.]+)')
        p_f = re.compile(r'F([-\d\.]+)')

        current_feed = 500.0

        for line in lines:
            original_line = line.strip()
            if not original_line or original_line.startswith(';'):
                new_gcode.append(original_line)
                continue
            
            # 1. Parsing
            target_x = self.current_x
            target_y = self.current_y
            target_z = 0.0
            has_move = False

            mx = p_x.search(original_line)
            if mx: 
                target_x = float(mx.group(1))
                has_move = True
            
            my = p_y.search(original_line)
            if my: 
                target_y = float(my.group(1))
                has_move = True
                
            mz = p_z.search(original_line)
            if mz: target_z = float(mz.group(1))

            mf = p_f.search(original_line)
            if mf: current_feed = float(mf.group(1))

            if not has_move:
                new_gcode.append(original_line)
                continue

            # --- GET CURRENT ACTIVE BACKLASH ---
            # Backlash is calculated based on where we ARE (self.current_x), not where we are going.
            active_bx, active_by = self.get_current_backlash(self.current_x)

            # --- LOGIC X ---
            dx = target_x - self.current_x
            if abs(dx) > self.threshold:
                new_dir_x = 1 if dx > 0 else -1
                
                if self.dir_x != 0 and new_dir_x != self.dir_x:
                    # Use dynamically calculated BX
                    change = active_bx if new_dir_x == 1 else -active_bx
                    self.offset_x += change
                    
                    phys_x = self.current_x + self.offset_x
                    phys_y = self.current_y + self.offset_y
                    if phys_x < 0: phys_x = 0
                    if phys_y < 0: phys_y = 0
                    
                    new_gcode.append(f"; Fix X (Var: {active_bx:.3f})")
                    new_gcode.append(f"G0 X{phys_x:.3f} Y{phys_y:.3f} F{self.safe_feed}")
                    
                self.dir_x = new_dir_x

            # --- LOGIC Y ---
            dy = target_y - self.current_y
            if abs(dy) > self.threshold:
                new_dir_y = 1 if dy > 0 else -1
                
                if self.dir_y != 0 and new_dir_y != self.dir_y:
                    # Use dynamically calculated BY
                    change = active_by if new_dir_y == 1 else -active_by
                    self.offset_y += change
                    
                    phys_x = self.current_x + self.offset_x
                    phys_y = self.current_y + self.offset_y
                    if phys_x < 0: phys_x = 0
                    if phys_y < 0: phys_y = 0
                    
                    new_gcode.append(f"; Fix Y (Var: {active_by:.3f})")
                    new_gcode.append(f"G0 X{phys_x:.3f} Y{phys_y:.3f} F{self.safe_feed}")

                self.dir_y = new_dir_y

            # --- OUTPUT ---
            final_x = target_x + self.offset_x
            final_y = target_y + self.offset_y
            
            if final_x < 0: final_x = 0
            if final_y < 0: final_y = 0

            cmd = "G0" if "G0" in original_line.upper() else "G1"
            out = f"{cmd} X{final_x:.3f} Y{final_y:.3f}"
            if target_z != 0: out += f" Z{target_z:.3f}"
            if cmd == "G1": out += f" F{int(current_feed)}"
            
            new_gcode.append(out)
            
            self.current_x = target_x
            self.current_y = target_y

        with open(output_file, 'w') as f:
            f.write("\n".join(new_gcode))
        print(f"Finished! Variable compensation saved to {output_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Processes G-code to insert backlash compensation, dynamically adjusting magnitude based on X-axis position.")
    parser.add_argument("input", help="Input G-code file")
    parser.add_argument("output", help="Output G-code file")
    
    # NEW PARAMETERS
    parser.add_argument("--bx_start", type=float, default=0.5, help="Backlash for X at start (X=0) in mm")
    parser.add_argument("--bx_end", type=float, default=0.5, help="Backlash for X at end (X=max) in mm")
    
    parser.add_argument("--by_start", type=float, default=3.2, help="Backlash for Y at start (X=0) in mm")
    parser.add_argument("--by_end", type=float, default=1.6, help="Backlash for Y at end (X=max) in mm")
    
    parser.add_argument("--max_x", type=float, default=150.0, help="Maximum table width (for calculation) in mm")
    
    args = parser.parse_args()
    
    fixer = VariableBacklashFix(
        args.bx_start, args.bx_end, 
        args.by_start, args.by_end, 
        args.max_x
    )
    fixer.process(args.input, args.output)
