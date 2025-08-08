from flask import Flask, request, jsonify, send_file, render_template
from flask_cors import CORS
import os
import subprocess
import json
import platform
import sys

from openai_integration import get_openai_3d_response, get_openai_2d_response, get_api_key_status

app = Flask(__name__)
CORS(app)

# Dosya yolları
CHAT_HISTORY_3D = "chat_history_3d.json"
CHAT_HISTORY_2D = "chat_history_2d.json"
GENERATED_OPENSCAD_SCRIPT = "static/openscad/generated_openscad_script.scad"
GENERATED_STL_FILE = "static/openscad/generated_3d.stl"
GENERATED_KICAD_SCRIPT = "static/kicad/generated_kicad_script.py"
GENERATED_PNG_FILE = "static/kicad/generated_2d.png"

def load_chat_history(file_path):
    """JSON dosyasından chat geçmişini yükler"""
    if os.path.exists(file_path):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    return []

def save_chat_history(file_path, chat_history):
    """Chat geçmişini JSON dosyasına kaydeder"""
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(chat_history, f, ensure_ascii=False, indent=2)
    except IOError as e:
        print(f"Chat geçmişi kaydedilemedi: {e}")

def run_python_script(script_path):
    """Python script'ini güvenli şekilde çalıştırır"""
    try:
        # Önce mevcut Python interpreter ile dene
        result = subprocess.run([sys.executable, script_path], 
                              capture_output=True, text=True, timeout=30,
                              cwd=os.getcwd())
        
        if result.returncode == 0:
            print(f"Script başarıyla çalıştırıldı: {script_path}")
            print(f"Çıktı: {result.stdout}")
            return True, result.stdout
        else:
            print(f"Script hatası: {result.stderr}")
            return False, result.stderr
            
    except subprocess.TimeoutExpired:
        return False, "Script zaman aşımı (30s)"
    except Exception as e:
        return False, f"Script çalıştırma hatası: {str(e)}"

@app.route("/reset-history", methods=["POST"])
def reset_history():
    """Chat geçmişini temizler"""
    try:
        data = request.get_json() or {}
        history_type = data.get("type", "all")
    except:
        history_type = "all"
    
    if history_type == "3d" or history_type == "all":
        save_chat_history(CHAT_HISTORY_3D, [])
    
    if history_type == "2d" or history_type == "all":
        save_chat_history(CHAT_HISTORY_2D, [])
    
    message = f"{'Tüm' if history_type == 'all' else history_type.upper()} geçmişi temizlendi."
    return jsonify({"status": "ok", "message": message})

@app.route("/api-status", methods=["GET"])
def api_status():
    """OpenAI API anahtarının durumunu kontrol eder"""
    key_available, message = get_api_key_status()
    
    chat_history_3d = load_chat_history(CHAT_HISTORY_3D)
    chat_history_2d = load_chat_history(CHAT_HISTORY_2D)
    
    return jsonify({
        "api_key_available": key_available,
        "message": message,
        "chat_history_3d_count": len(chat_history_3d),
        "chat_history_2d_count": len(chat_history_2d)
    })

@app.route("/generate-openscad", methods=["POST"])
def generate_and_run_3d():
    """3D CAD tasarımı için endpoint"""
    try:
        user_prompt = request.json.get("prompt")
        if not user_prompt:
            return jsonify({"error": "Prompt is missing"}), 400

        print(f"3D CAD Prompt: {user_prompt}")
        
        # Chat geçmişini yükle ve güncelle
        chat_history = load_chat_history(CHAT_HISTORY_3D)
        chat_history.append({"role": "user", "content": user_prompt})

        # OpenAI API kontrolü
        key_available, key_message = get_api_key_status()
        if not key_available:
            return jsonify({
                "status": "error",
                "error": f"OpenAI API anahtarı hatası: {key_message}"
            }), 400
        
        # OpenSCAD kodu üret
        generated_code = get_openai_3d_response(user_prompt, chat_history)
        
        # Chat geçmişini kaydet
        chat_history.append({"role": "assistant", "content": generated_code})
        save_chat_history(CHAT_HISTORY_3D, chat_history)

        # OpenSCAD dosyasını oluştur
        os.makedirs("static/openscad", exist_ok=True)
        with open(GENERATED_OPENSCAD_SCRIPT, "w", encoding="utf-8") as f:
            f.write(generated_code)
        
        print(f"OpenSCAD dosyası oluşturuldu: {GENERATED_OPENSCAD_SCRIPT}")
        
        # STL dosyası oluşturmaya çalış
        stl_created = False
        stl_error = None
        
        try:
            cmd = ['openscad', '-o', GENERATED_STL_FILE, GENERATED_OPENSCAD_SCRIPT]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                print(f"STL dosyası oluşturuldu: {GENERATED_STL_FILE}")
                stl_created = True
            else:
                stl_error = result.stderr
                
        except subprocess.TimeoutExpired:
            stl_error = "OpenSCAD zaman aşımı (60s)"
        except FileNotFoundError:
            stl_error = "OpenSCAD bulunamadı. Lütfen OpenSCAD'ı yükleyin."
        except Exception as e:
            stl_error = f"OpenSCAD çalıştırma hatası: {str(e)}"
        
        # Yanıt hazırla
        response_data = {
            "status": "success",
            "ai_used": "OpenAI GPT-4o",
            "generated_code": generated_code,
            "script_path": GENERATED_OPENSCAD_SCRIPT,
            "stl_created": stl_created
        }
        
        if stl_created:
            response_data["stl_path"] = GENERATED_STL_FILE
        else:
            response_data["stl_error"] = stl_error
            
        return jsonify(response_data)
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500

@app.route("/generate-kicad", methods=["POST"])
def generate_and_run_circuit():
    """2D devre çizimi için endpoint"""
    try:
        user_prompt = request.json.get("prompt")
        if not user_prompt:
            return jsonify({"error": "Prompt is missing"}), 400

        print(f"Devre Prompt: {user_prompt}")
        
        # Chat geçmişini yükle ve güncelle
        chat_history = load_chat_history(CHAT_HISTORY_2D)
        chat_history.append({"role": "user", "content": user_prompt})

        # OpenAI API kontrolü
        key_available, key_message = get_api_key_status()
        if not key_available:
            return jsonify({
                "status": "error",
                "error": f"OpenAI API anahtarı hatası: {key_message}"
            }), 400
        
        # Python kodu üret
        generated_code = get_openai_2d_response(user_prompt, chat_history)
        print(f"Üretilen kod uzunluğu: {len(generated_code)} karakter")
        
        # Chat geçmişini kaydet
        chat_history.append({"role": "assistant", "content": generated_code})
        save_chat_history(CHAT_HISTORY_2D, chat_history)

        # Python script dosyasını oluştur
        os.makedirs("static/kicad", exist_ok=True)
        with open(GENERATED_KICAD_SCRIPT, "w", encoding="utf-8") as f:
            f.write(generated_code)
        
        print(f"Python script dosyası oluşturuldu: {GENERATED_KICAD_SCRIPT}")
        

        # Mevcut PNG dosyasını sil (yenileme için)
        if os.path.exists(GENERATED_PNG_FILE):
            try:
                os.remove(GENERATED_PNG_FILE)
                print(f"Mevcut PNG dosyası silindi: {GENERATED_PNG_FILE}")
            except Exception as e:
                print(f"PNG dosyası silinemedi: {e}")
                
        # Script'i çalıştır
        success, output = run_python_script(GENERATED_KICAD_SCRIPT)
        
        # PNG dosyasının oluşup oluşmadığını kontrol et
        png_created = success and os.path.exists(GENERATED_PNG_FILE)
        
        if png_created:
            print(f"PNG dosyası başarıyla oluşturuldu: {GENERATED_PNG_FILE}")
        else:
            print(f"PNG dosyası oluşturulamadı. Hata: {output}")
        
        # Yanıt hazırla
        response_data = {
            "status": "success",
            "ai_used": "OpenAI GPT-4o", 
            "generated_code": generated_code,
            "script_path": GENERATED_KICAD_SCRIPT,
            "png_created": png_created, 
            "script_output": output
        }
        
        if png_created:
            response_data["output_file"] = GENERATED_PNG_FILE
        else:
            response_data["png_error"] = output 
            
        return jsonify(response_data)
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500
    
@app.route("/undo", methods=["POST"])
def undo():
    """Son mesajları geri alır"""
    try:
        data = request.get_json()
        chat_type = data.get("type", "3d")
        updated_history = data.get("chat_history", [])
        
        # Chat history'yi güncelle
        if chat_type == "3d":
            save_chat_history(CHAT_HISTORY_3D, updated_history)
        elif chat_type == "2d":
            save_chat_history(CHAT_HISTORY_2D, updated_history)
        
        return jsonify({
            "status": "success",
            "message": "Son mesaj geri alındı",
            "remaining_messages": len(updated_history)
        })
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500

@app.route("/chat-history", methods=["GET"])
def get_chat_history():
    """Chat geçmişini döndürür"""
    history_type = request.args.get("type", "all")
    
    if history_type == "3d":
        chat_history = load_chat_history(CHAT_HISTORY_3D)
        return jsonify({
            "type": "3d",
            "chat_history": chat_history,
            "message_count": len(chat_history)
        })
    elif history_type == "2d":
        chat_history = load_chat_history(CHAT_HISTORY_2D)
        return jsonify({
            "type": "2d", 
            "chat_history": chat_history,
            "message_count": len(chat_history)
        })
    else:  # all
        chat_history_3d = load_chat_history(CHAT_HISTORY_3D)
        chat_history_2d = load_chat_history(CHAT_HISTORY_2D)
        return jsonify({
            "type": "all",
            "chat_history_3d": chat_history_3d,
            "chat_history_2d": chat_history_2d,
            "message_count_3d": len(chat_history_3d),
            "message_count_2d": len(chat_history_2d)
        })

@app.route("/", methods=["GET"])
def home():
    """Ana sayfa"""
    key_available, key_message = get_api_key_status()
    
    return jsonify({
        "message": "Flask Tasarım API Server",
        "openai_status": {
            "available": key_available,
            "message": key_message
        },
        "endpoints": {
            "GET /api-status": "OpenAI API durumunu kontrol et",
            "GET /chat-history": "Chat geçmişini görüntüle",
            "POST /reset-history": "Chat geçmişini temizle",
            "POST /generate-openscad": "3D CAD tasarımı (OpenSCAD)",
            "POST /generate-kicad": "2D devre çizimi (PNG)"
        }
    })

@app.route('/interface')
def index():
    return render_template('test.html')

if __name__ == "__main__":
    print("Flask Server başlatılıyor...")
    print("Test etmek için: http://localhost:5000")
    
    # API anahtarı durumunu kontrol et
    key_available, key_message = get_api_key_status()
    print(f"OpenAI API Durumu: {key_message}")
    
    if not key_available:
        print("OpenAI API anahtarı ayarlamak için:")
        print("  Linux/Mac: export AZURE_OPENAI_API_KEY='your-api-key-here'")
        print("  Windows: set AZURE_OPENAI_API_KEY=your-api-key-here")
    
    print("\nEndpoints:")
    print("  - GET /api-status: API durumu")
    print("  - POST /generate-openscad: 3D CAD tasarımı")
    print("  - POST /generate-kicad: 2D devre çizimi (PNG)")
    print("  - GET /chat-history: Sohbet geçmişi")
    print("  - POST /reset-history: Geçmişi temizle")
    
    app.run(debug=True, port=5000)