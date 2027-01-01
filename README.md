# Product Extraction and Structuring

Flask prototype that extracts product information from pasted HTML and uses a Groq-compatible AI API to structure it.

## Local setup

```sh
python -m pip install -r requirements.txt
python app.py
```

Set `OPENAI_API_KEY` in your local environment to a Groq API key (the OpenAI client uses Groq's compatible endpoint). Open `http://127.0.0.1:5000`, paste HTML you are authorized to process, and use the extraction or optimization workflow. Results are saved to `data/products.json`.

The model can omit or misinterpret details. Verify every extracted price, benefit, and recommendation against the source. Do not use this as a medical or product-claims authority. The app is a local prototype, not a secure multi-user service.

## Author

[Indira Keerthana](https://github.com/IndiraKeerthana)
