from openai import AzureOpenAI
import os
from typing import List, Dict, Tuple
from dotenv import load_dotenv

load_dotenv() 

# Azure OpenAI yapılandırması: endpoint kısmına kendi azure linkinizi ekleyin.
endpoint = "https://kullanıcıadınız.openai.azure.com/"
model_name = "gpt-4o"
deployment = "gpt-4o"
api_version = "2024-12-01-preview"

# Azure OpenAI client'ı oluştur
client = AzureOpenAI(
    api_version=api_version,
    azure_endpoint=endpoint,
    api_key=os.getenv('AZURE_OPENAI_API_KEY'),
)

def get_openai_3d_response(prompt: str, chat_history: List[Dict]) -> str:
    """OpenSCAD kodu üretir"""
    system_prompt = """You are an expert OpenSCAD code generator. Generate ONLY OpenSCAD code that creates 3D models.

CRITICAL REQUIREMENTS:
1. Output ONLY OpenSCAD code - no explanations, markdown, or other text
2. Use Turkish comments for code documentation
3. Create parametric designs with variables
4. Include proper module structure
5. Set $fn for smooth curves
6. Use realistic dimensions in millimeters

TEMPLATE STRUCTURE:
```openscad
// Parametreler
genislik = 40;
yukseklik = 30;
derinlik = 20;
cidar_kalinligi = 2;
$fn = 50;

// Ana modül
module ana_nesne() {
    difference() {
        // Dış şekil
        cube([genislik, derinlik, yukseklik], center=true);
        
        // İç boşluk
        translate([0, 0, cidar_kalinligi])
            cube([genislik-2*cidar_kalinligi, derinlik-2*cidar_kalinligi, yukseklik], center=true);
    }
}

// Nesneyi oluştur
ana_nesne();
```

BASIC PRIMITIVES:
- cube([x,y,z]) - box
- sphere(r) - sphere
- cylinder(h,r) - cylinder
- cylinder(h,r1,r2) - cone

TRANSFORMATIONS:
- translate([x,y,z]) - move
- rotate([x,y,z]) - rotate
- scale([x,y,z]) - scale
- mirror([x,y,z]) - mirror

BOOLEAN OPERATIONS:
- union() - combine
- difference() - subtract
- intersection() - intersect

2D TO 3D:
- linear_extrude(height) - extrude 2D to 3D
- rotate_extrude() - revolve around axis
- square([x,y]) - 2D rectangle
- circle(r) - 2D circle

ADVANCED:
- hull() - convex hull
- minkowski() - minkowski sum
- for loops for repetition
- if/else conditions

DESIGN PRINCIPLES:
- Use parametric variables at top
- Create reusable modules
- Add Turkish comments explaining purpose
- Use realistic millimeter dimensions
- Set $fn=50 for smooth curves
- Design for 3D printing (avoid overhangs)

EXAMPLE PATTERNS:
- Hollow objects: difference() with inner subtraction
- Repeated elements: for loops
- Complex shapes: hull() between primitives
- Rounded edges: minkowski() with sphere

Generate clean, functional OpenSCAD code following this pattern."""

    try:
        messages = [{"role": "system", "content": system_prompt}]
        
        # Son 10 mesajı al
        recent_history = chat_history[-10:] if len(chat_history) > 10 else chat_history
        for msg in recent_history:
            messages.append({"role": msg["role"], "content": msg["content"]})
        
        response = client.chat.completions.create(
            model=deployment,  
            messages=messages,
            max_tokens=1000,
            temperature=0.7
        )

        generated_code = response.choices[0].message.content
        
        # OpenSCAD kodunu temizle
        if "```openscad" in generated_code:
            start = generated_code.find("```openscad") + 11
            end = generated_code.find("```", start)
            generated_code = generated_code[start:end].strip()
        elif "```" in generated_code:
            start = generated_code.find("```") + 3
            end = generated_code.find("```", start)
            generated_code = generated_code[start:end].strip()
        
        return generated_code
        
    except Exception as e:
        print(f"OpenAI API hatası (3D): {str(e)}")
        return create_fallback_3d_code()

def get_openai_2d_response(prompt: str, chat_history: List[Dict]) -> str:
    """2D devre tasarımı için Python kodu üretir"""
    system_prompt = """You are a PCB design expert that creates circuit diagrams using schemdraw library. Generate ONLY Python code that creates PNG files representing circuit schematics.

CRITICAL REQUIREMENTS:
1. Output ONLY Python code - no explanations, markdown, or other text
2. MUST create "static/kicad/generated_2d.png" file
3. Use schemdraw library for professional circuit diagrams
4. Always include import statements and error handling
5. Always include main() function and os.makedirs()

TEMPLATE STRUCTURE:
```python
import os
import schemdraw
import schemdraw.elements as elm

def create_circuit():
    os.makedirs("static/kicad", exist_ok=True)
    
    # Create drawing with PNG output
    with schemdraw.Drawing(file="static/kicad/generated_2d.png", show=False) as d:
        # Add circuit elements here
        d += elm.Resistor().right().label('R1\\n1kΩ')
        d += elm.Capacitor().down().label('C1\\n100nF')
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
```

SCHEMDRAW ELEMENTS:
- Resistor: elm.Resistor().label('1kΩ')
- Capacitor: elm.Capacitor().label('100nF')
- Inductor: elm.Inductor().label('10mH')
- Diode: elm.Diode().label('D1')
- LED: elm.LED().label('LED1')
- Transistor: elm.BjtNpn().label('Q1')
- Op-amp: elm.Opamp()
- Voltage source: elm.SourceV().label('5V')
- Current source: elm.SourceI().label('1A')
- Ground: elm.Ground()
- VCC/VDD: elm.VDD().label('VCC')

DIRECTIONS:
- .right() - go right
- .left() - go left  
- .up() - go up
- .down() - go down

CONNECTIONS:
- Elements connect automatically in sequence
- Use d.push() and d.pop() for branching
- Use .at() for specific positioning

LABELS:
- .label('text') - add component label
- .label('text', loc='top') - label position
- Use \\n for multi-line labels

EXAMPLE PATTERNS:
- Series circuit: R1.right() → C1.right() → L1.right()
- Parallel branch: use push()/pop()
- Op-amp circuits: elm.Opamp() with input/output connections
- Power supplies: SourceV with Ground

DESIGN PRINCIPLES:
- Use realistic component values
- Add proper labels with units
- Include ground connections
- Use clear component identifiers (R1, C1, etc.)
- Create readable, professional schematics

Generate clean, functional Python code using schemdraw that creates professional circuit diagrams in PNG format."""

    try:
        messages = [{"role": "system", "content": system_prompt}]
        
        # Son 10 mesajı al
        recent_history = chat_history[-10:] if len(chat_history) > 10 else chat_history
        for msg in recent_history:
            messages.append({"role": msg["role"], "content": msg["content"]})
        
        print(f"\n=== OpenAI'ye gönderilen 2D prompt: {prompt} ===")
        
        response = client.chat.completions.create(
            model=deployment,  
            messages=messages,
            max_tokens=1200,
            temperature=0.7
        )
        
        generated_code = response.choices[0].message.content
        print(f"OpenAI'den gelen yanıt uzunluğu: {len(generated_code)} karakter")
        
        # Python kodunu temizle
        if "```python" in generated_code:
            start = generated_code.find("```python") + 9
            end = generated_code.find("```", start)
            generated_code = generated_code[start:end].strip()
        elif "```" in generated_code:
            start = generated_code.find("```") + 3
            end = generated_code.find("```", start)
            generated_code = generated_code[start:end].strip()
        
        print(f"Temizlenen kod uzunluğu: {len(generated_code)} karakter")
        return generated_code
        
    except Exception as e:
        print(f"OpenAI API hatası (2D): {str(e)}")
        return create_fallback_2d_code()

def create_fallback_3d_code() -> str:
    """3D için fallback OpenSCAD kodu"""
    return """// Basit kutu - Fallback
genislik = 40;
yukseklik = 30; 
derinlik = 20;
cidar_kalinligi = 2;
$fn = 50;

module basit_kutu() {
    difference() {
        cube([genislik, derinlik, yukseklik], center=true);
        translate([0, 0, cidar_kalinligi])
            cube([genislik-2*cidar_kalinligi, 
                  derinlik-2*cidar_kalinligi, 
                  yukseklik], center=true);
    }
}

basit_kutu();"""

def create_fallback_2d_code() -> str:
    """2D için fallback Python kodu"""
    return '''import os
import schemdraw
import schemdraw.elements as elm

def create_circuit():
    """Fallback LED devresi schemdraw ile oluştur"""
    try:
        os.makedirs("static/kicad", exist_ok=True)
        
        # Schemdraw ile PNG oluştur
        with schemdraw.Drawing(file="static/kicad/generated_2d.png", show=False) as d:
            d += elm.SourceV().label('5V')
            d += elm.Resistor().right().label('R1\\n330Ω')
            d += elm.LED().right().label('LED1')
            d += elm.Line().down()
            d += elm.Ground()
            
        print("Fallback LED circuit PNG created with schemdraw")
        return True
        
    except Exception as e:
        print(f"Fallback PNG creation error: {e}")
        return False

def main():
    """Ana fonksiyon"""
    try:
        return create_circuit()
    except Exception as e:
        print(f"Main function error: {e}")
        return False

if __name__ == "__main__":
    main()'''

def get_api_key_status() -> Tuple[bool, str]:
    """OpenAI API anahtarının durumunu kontrol eder"""
    api_key = os.getenv('AZURE_OPENAI_API_KEY')
    
    if not api_key:
        return False, "AZURE_OPENAI_API_KEY environment variable bulunamadı"
    
    return True, "API anahtarı mevcut"

def test_openai_integration():
    """OpenAI entegrasyonunu test eder"""
    key_status, message = get_api_key_status()
    print(f"API Anahtar Durumu: {message}")
    
    if not key_status:
        print("API anahtarı ayarlamak için: export AZURE_OPENAI_API_KEY='your-api-key-here'")
        return
    
    test_history = [
        {"role": "user", "content": "Merhaba"},
        {"role": "assistant", "content": "Merhaba! Size nasıl yardımcı olabilirim?"}
    ]
    
    print("\n3D Test:")
    result_3d = get_openai_3d_response("Basit bir kutu oluştur", test_history)
    print(result_3d[:200] + "..." if len(result_3d) > 200 else result_3d)
    
    print("\n2D Test:")
    result_2d = get_openai_2d_response("LED devresi oluştur", test_history)
    print(result_2d[:200] + "..." if len(result_2d) > 200 else result_2d)

if __name__ == "__main__":
    test_openai_integration()
