from openai import OpenAI
from bs4 import BeautifulSoup
import os
import json
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)


def clean_html(html_content: str) -> str:
    soup = BeautifulSoup(html_content, "html.parser")

    for tag in soup(["script", "style", "noscript", "svg", "header", "footer", "nav"]):
        tag.decompose()

    text = soup.get_text(separator="\n", strip=True)
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    clean_text = "\n".join(lines)

    return clean_text[:15000]


def extract_product_from_html(html_content: str) -> list:
    """
    AI Agent that extracts ALL products from HTML.
    Returns a list of products.
    """

    cleaned_text = clean_html(html_content)

    extraction_prompt = f"""
You are a Product Extraction Agent.

Extract ALL products from the content below.

For every product extract:
- brand
- name
- price
- category (use "Fish Oil" or "Vitamin K2 MK-7" if possible)
- benefits (list of 3 to 5 short benefits)

Return ONLY a valid JSON list like this:
[
    {{
        "brand": "",
        "name": "",
        "price": "",
        "category": "",
        "benefits": []
    }},
    {{
        "brand": "",
        "name": "",
        "price": "",
        "category": "",
        "benefits": []
    }}
]

Important:
- Return a list even if there is only one product
- Do not return a single object
- Do not add any explanation

Content:
{cleaned_text}
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are a precise product extraction agent. Always return only a valid JSON list."},
            {"role": "user", "content": extraction_prompt}
        ],
        temperature=0
    )

    raw_result = response.choices[0].message.content.strip()

    try:
        if raw_result.startswith("```"):
            raw_result = raw_result.strip("`").replace("json", "", 1).strip()

        products = json.loads(raw_result)

        # Ensure it is always a list
        if isinstance(products, dict):
            products = [products]

        return products

    except Exception as e:
        print("Error while parsing:", e)
        return [{
            "brand": "Unknown",
            "name": "Unknown Product",
            "price": "N/A",
            "category": "Fish Oil",
            "benefits": ["Could not extract benefits"]
        }]