google_api_key="AQ.Ab8RN6L0WdsseLCnDH489onhHrHVGv1wf7aAwxGDsj9pf5AlcA"

from google import genai

client=genai.Client(api_key=google_api_key)
prompt="Describe django in less than 30 words"

response=client.models.generate_content(
    model="gemini-3.5-flash",
    contents=[prompt]
)

print(response.text)
