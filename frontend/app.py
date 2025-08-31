import streamlit as st
import requests

BACKEND_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Conversational Buying Assistant", page_icon="🛒", layout="wide")
st.title("🛒 Conversational Buying Assistant")

if "messages" not in st.session_state:
    st.session_state.messages = []

user_input = st.chat_input("Type your purchase request here...")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})

    try:
        # Step 1: Parse request
        resp = requests.post(f"{BACKEND_URL}/llm/parse", json={"text": user_input}, timeout=300)
        resp.raise_for_status()
        parsed = resp.json()

        if parsed.get("clarification_needed"):
            bot_reply = f"🤔 {parsed.get('clarification_question')}"
        else:
            # Step 2: Show parsed request
            bot_reply = f"""
            ✅ **Parsed & Normalized Request:**
            - Item: {parsed.get('item')}
            - Quantity: {parsed.get('quantity')}
            - Max Price: {parsed.get('max_price')} {parsed.get('currency') or ''}
            - Vendor Preference: {', '.join(parsed.get('vendor_preference') or [])}
            - Delivery: {parsed.get('delivery_deadline_days')} days
            """

            # Step 3: Fetch product recommendations
            try:
                prod_resp = requests.post(f"{BACKEND_URL}/products/search", json=parsed, timeout=120)
                prod_resp.raise_for_status()
                products = prod_resp.json().get("products", [])

                if products:
                    bot_reply += "\n\n### 🛍️ Recommendations:\n"
                    for p in products:
                        bot_reply += (
                            f"- [{p['name']}]({p['link']}) — ₹{p['price']}  \n"
                            f"  **Match:** {p['match_percent']}%\n"
                        )
                else:
                    bot_reply += "\n⚠️ No products found."
            except Exception as e:
                bot_reply += f"\n⚠️ Product search failed: {e}"

    except Exception as e:
        bot_reply = f"⚠️ Error contacting backend: {e}"

    st.session_state.messages.append({"role": "assistant", "content": bot_reply})

# Render chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
