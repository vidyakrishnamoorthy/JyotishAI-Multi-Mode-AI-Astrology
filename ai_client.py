from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()

def model_client(question):
    resp = client.responses.create(
        model="gpt-4o-mini",
        input= question,
    )
    return resp.output_text