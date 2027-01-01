from flask import Flask, render_template, request, redirect, url_for
import json
import os
from dotenv import load_dotenv
from agents.extractor import extract_product_from_html   # ← Added this
from agents.ProductOptimizer import improve_all_products, cleanproduct  # ← Added this

load_dotenv()

app = Flask(__name__)

PRODUCTS_FILE = "data/products.json"

os.makedirs("data", exist_ok=True)

if not os.path.exists(PRODUCTS_FILE):
    with open(PRODUCTS_FILE, "w") as f:
        json.dump([], f)


def load_products():
    """Load all products from JSON file"""
    try:
        with open(PRODUCTS_FILE, "r") as f:
            content = f.read().strip()
            if not content:          # File is empty
                return []
            return json.loads(content)
    except (json.JSONDecodeError, FileNotFoundError):
        return []
    


def save_products(products):
    with open(PRODUCTS_FILE, "w") as f:
        json.dump(products, f, indent=4)


@app.route("/")
def home():
    products = load_products()
    return render_template("index.html", products=products)


@app.route("/add-product", methods=["GET", "POST"])
def add_product():
    if request.method == "POST":
        html_content = request.form.get("html_content")

        if not html_content or html_content.strip() == "":
            return render_template("add_product.html", error="Please paste HTML content")

        try:
            extracted_products = extract_product_from_html(html_content)

            if not extracted_products:
                return render_template("add_product.html", error="No valid products were extracted.")
            products = load_products()
            products.extend(extracted_products)   # Important
            save_products(products)

            return redirect(url_for("home"))

        except Exception as e:
            return render_template("add_product.html", error="Product extraction failed. Check your setup and try again.")

    return render_template("add_product.html")

@app.route("/optimize", methods=["GET", "POST"])

def optimize():
    products = load_products()
    if not products:
        return redirect(url_for("home"))
    
    products = cleanproduct(products)
    improved_products = improve_all_products(products)

    save_products(improved_products)

    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run()
