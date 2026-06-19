import os
import json
import pyaudio
from vosk import Model, KaldiRecognizer

def test():
    model_path = "data/models/vosk_model_small"
    if not os.path.exists(model_path):
        print(f"Model path {model_path} not found.")
        return
        
    print("Loading model...")
    model = Model(model_path)
    rec = KaldiRecognizer(model, 16000)
    
    p = pyaudio.PyAudio()
    print("Opening stream...")
    try:
        stream = p.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=16000,
            input=True,
            frames_per_buffer=4000
        )
    except Exception as e:
        print(f"Failed to open microphone: {e}")
        return
        
    stream.start_stream()
    print("Microphone listening... Speak into your mic now! (Listening for 5 seconds)")
    
    for i in range(40):  # ~5 seconds
        data = stream.read(2000, exception_on_overflow=False)
        if rec.AcceptWaveform(data):
            res = json.loads(rec.Result())
            text = res.get("text", "")
            if text:
                print(f"Intermediate: {text}")
        else:
            partial = json.loads(rec.PartialResult())
            p_text = partial.get("partial", "")
            if p_text:
                print(f"Partial: {p_text}")
                
    final = json.loads(rec.FinalResult())
    print(f"Final: {final.get('text', '')}")
    
    stream.stop_stream()
    stream.close()
    p.terminate()

if __name__ == "__main__":
    test()
