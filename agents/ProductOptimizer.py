import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()



client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"), base_url = "https://api.groq.com/openai/v1")

def improve_product(product):
        prompt = f"""You are an experienced product Optimizer.
        Your task is to take the product information and structure it properly.
        Your ultimate task is to make the product info suitable for AL search.
        Current Product:
        {json.dumps(product, indent=2)}
        You will give output in only and only JSON format.
        You will do following things: 
        1. Mention the Brand name clearly and in proper format.
        2. Mention the product name clearly and in proper format.
        3. Mention the product category name clearly and in proper format.
        4. Preserve the source price and currency; never guess or convert without a supplied exchange rate.
        5. List only benefits supported by the original product information.
        6. Add a new feature best for.
        7. Using your knowledge, write for whom the product is best suitable for.
        Use the following format, and RETURN VALID JSON ONLY with these keys only:
        {{
        "brand": "",
        "name": "",
        "price": "",
        "category": "",
        "benefits": [],
        "best_for": ""
        }}
        constraint: "Output should be valid json"
        """

        try: 
                response = client.chat.completions.create(
                        model = "llama-3.3-70b-versatile", 
                        messages = [
                                {
                                        "role": "system", 
                                        "content": "You are a experienced GEO optimizer, which optimizes product info to make it perfect for AI search visibility."
                                }, 
                                {
                                "role": "user", 
                                "content": prompt
                                }
                        ]
                )
        except Exception as e:
                print(e)
                return product

        raw_res = response.choices[0].message.content.strip()
        try:
                if raw_res.startswith("```"):
                        raw_res = raw_res.split("\n", 1)[-1].removesuffix("```").strip()
                improved_product = json.loads(raw_res)
                return improved_product if isinstance(improved_product, dict) else product
        except Exception as e:
                print("Agent error:",e)
                product["best_for"]="General"
                return product

def cleanproduct(product):
        cleaned = []
        seen = set()

        for item in product:
                if not isinstance(item, dict):
                        continue  # Skip if item is not a dictionary
                brand = str(item.get("brand","")).strip()
                name = str(item.get("name","")).strip()
                price = str(item.get("price","")).strip()
                benefits = item.get("benefits", [])

                if not brand or not name or not price:
                        continue  # Skip if any of the required fields are empty

                if not isinstance(benefits, list) or not benefits:
                        continue  # Skip if benefits are empty or less than 4

                unique = (brand.lower(), name.lower(), price.lower())
                if unique in seen:
                        continue  # Skip if this combination has already been seen
                seen.add(unique)
                cleaned.append(item)

        return cleaned

def improve_all_products(products):
        improved_products = []
        for product in products:
                if isinstance(product, dict):
                        improved_product = improve_product(product)
                        improved_products.append(improved_product)
        return improved_products
