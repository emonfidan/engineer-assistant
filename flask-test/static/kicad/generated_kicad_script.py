import os
import schemdraw
import schemdraw.elements as elm
import schemdraw.segments as seg

def create_circuit():
    os.makedirs("static/kicad", exist_ok=True)
    
    # Create drawing with PNG output
    with schemdraw.Drawing(file="static/kicad/generated_2d.png", show=False) as d:
        # Add title at the top with white space
        d += elm.Label('Işığa Duyarlı LED Devresi', loc='top', size=16).at((0, 2))
        
        # Circuit elements
        d += elm.SourceV().right().label('9V')
        d += elm.Resistor().right().label('R1\n220Ω')
        d.push()
        d += elm.LED().right().label('LED1\nAnode →')
        d.pop()
        d += elm.Line().down(2)
        d += elm.Photodiode().right().label('Işık Sensörü', loc='bottom')
        d += elm.Line().up(2).at(d[-1].end)  # Connect photodiode back to resistor
        d += elm.Ground()
    
    return True

def main():
    try:
        create_circuit()
        print("PNG created: static/kicad/generated_2d.png")
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    main()