import os
from cartesia import Cartesia
from dotenv import load_dotenv

load_dotenv()

client = Cartesia(api_key=os.environ.get("CARTESIA_API_KEY"))

print("Generating test audio from Cartesia...")
audio = client.tts.generate(
    model_id="sonic-3.6",
    transcript="Hej! Freja är redo för svenskt tal.",
    voice="bcdcad6d-4eb6-4a71-89fd-1ae2ce9f95d8",
    output_format={
        "container": "wav",
        "encoding": "pcm_s16le",
        "sample_rate": 44100,
    },
)

audio.write_to_file("test_output.wav")
print("Success! Saved audio to test_output.wav")