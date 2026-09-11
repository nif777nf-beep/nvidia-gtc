import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

api_key = os.getenv("NVIDIA_API_KEY")
print(f"API key cargada: {api_key[:15]}..." if api_key else "❌ API KEY NO CARGADA")

client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=api_key
)

try:
    response = client.chat.completions.create(
        model="nvidia/nemotron-3-nano-omni-30b-a3b-reasoning",
        messages=[
            {"role": "user", "content": "Di hola en una palabra."}
        ],
        temperature=0.2,
        max_tokens=500
    )
    print("--- RESPUESTA COMPLETA ---")
    print(response)
    print("--- SOLO CONTENIDO ---")
    print(response.choices[0].message.content)
except Exception as e:
    print(f"❌ ERROR: {type(e).__name__}: {e}")