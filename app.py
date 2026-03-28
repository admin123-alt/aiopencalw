import streamlit as st
import sqlite3
from litellm import completion

st.set_page_config(page_title="Your Exclusive AI Assistant", page_icon="🚀", layout="wide")

# ====================== Your Information ======================
YOUR_WECHAT = "sxjmx1314159"

WECHAT_SERVICE_QR = "https://i.ibb.co/PGX9SdNz/mmqrcode1774537585785.png"
ALIPAY_QR_URL = "https://i.ibb.co/G333Fyht/1774535882725.jpg"

st.title("🚀 Your Exclusive AI Assistant")
st.caption("✅ Support Alipay / WeChat Recharge · Lowest Price · All Models · Multi-functional AI Tools · Local Connection")

# ====================== Test Keys (Safe for Git) ======================
TEST_KEYS = {}
try:
    if "test_keys" in st.secrets:
        for api_key, data in st.secrets["test_keys"].items():
            TEST_KEYS[api_key] = {
                "balance": float(data.get("balance", 0.0)),
                "remark": data.get("remark", "")
            }
except:
    pass

# ====================== Database ======================
conn = sqlite3.connect("users.db", check_same_thread=False)
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS users 
             (api_key TEXT PRIMARY KEY, balance REAL DEFAULT 0, created_at TEXT, remark TEXT)''')
conn.commit()

# ====================== User Login ======================
st.sidebar.header("👤 User Login")
user_key = st.sidebar.text_input("Enter your API Key", type="password", key="user_key")

logged_in = False
current_balance = 0
remark = ""
is_db_user = False

if user_key:
    c.execute("SELECT balance, remark FROM users WHERE api_key=?", (user_key,))
    result = c.fetchone()
    
    if result:
        current_balance, remark = result
        logged_in = True
        is_db_user = True
        st.sidebar.success(f"✅ Logged in | Balance: ${current_balance:.2f} | {remark}")
    elif user_key in TEST_KEYS:
        data = TEST_KEYS[user_key]
        current_balance = data["balance"]
        remark = data["remark"]
        logged_in = True
        is_db_user = False
        st.sidebar.success(f"✅ Logged in (Test Key) | Balance: ${current_balance:.2f} | {remark}")
    else:
        st.sidebar.error("❌ Invalid Key")
else:
    st.sidebar.info("👈 Please log in to use")

# ====================== Function Menu ======================
st.sidebar.header("🛠️ Function Menu")
function = st.sidebar.radio("Select Function", [
    "💬 Smart LLM Chat",
    "📊 Make PPT",
    "🧠 Mind Map",
    "🌟 Horoscope",
    "🔀 MBTI Matching",
    "🖼️ Image Generation",
    "🔮 Fun Tarot",
    "📈 Daily Briefing"
])

# ====================== Available Models ======================
model_list = [
    "x-ai/grok-4.20-beta",
    "deepseek/deepseek-v3.2",
    "google/gemini-3-flash-preview",
    "x-ai/grok-4.1-fast",
    "openai/gpt-oss-120b",
    "qwen/qwen3-235b-a22b-2507"
]

# ====================== Main Area ======================
if logged_in and current_balance > 0:
    model = st.selectbox("Select Model", model_list, index=0)
    
    # ====================== Pricing Table ======================
    pricing_info = {
        "x-ai/grok-4.20-beta":          {"input": 0.0028, "output": 0.0084},
        "deepseek/deepseek-v3.2":       {"input": 0.00028, "output": 0.00056},
        "google/gemini-3-flash-preview":{"input": 0.00070, "output": 0.0042},
        "x-ai/grok-4.1-fast":           {"input": 0.00028, "output": 0.00070},
        "openai/gpt-oss-120b":          {"input": 0.000252, "output": 0.00112},
        "qwen/qwen3-235b-a22b-2507":    {"input": 0.000098, "output": 0.00014}
    }
    p = pricing_info.get(model, {"input": 0.001, "output": 0.004})

    if function == "💬 Smart LLM Chat":
        st.markdown(f"""
        <div style="background-color: #1e40af; padding: 16px; border-radius: 12px; margin: 12px 0; text-align: center;">
            <strong style="color: white;">💰 Current Model Pricing</strong><br><br>
            <span style="color: #93c5fd; font-size: 17px;">
                Input: <strong>${p['input']:.5f}</strong>　　|　　
                Output: <strong>${p['output']:.5f}</strong>
            </span>
        </div>
        """, unsafe_allow_html=True)

    # ====================== All AI-generated content now outputs in English ======================
    if function == "💬 Smart LLM Chat":
        st.subheader("💬 Smart LLM Chat")
        if "messages" not in st.session_state:
            st.session_state.messages = []
        
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
        
        if prompt := st.chat_input("Type your message..."):
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    response = completion(
                        model=f"openrouter/{model}",
                        messages=st.session_state.messages + [{"role": "user", "content": prompt}],
                        api_key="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",
                        temperature=0.7,
                        max_tokens=4096
                    )
                    answer = response.choices[0].message.content
                    usage = response.usage
                    cost = (usage.prompt_tokens * p["input"] + usage.completion_tokens * p["output"]) / 1000
                    
                    if is_db_user and cost > 0:
                        c.execute("""
                            UPDATE users 
                            SET balance = balance - ? 
                            WHERE api_key = ? AND balance >= ?
                        """, (cost, user_key, cost))
                        conn.commit()
                        if c.rowcount > 0:
                            c.execute("SELECT balance FROM users WHERE api_key=?", (user_key,))
                            current_balance = c.fetchone()[0]
                            st.success(f"✅ Deducted successfully! Cost: ${cost:.5f}, Remaining: ${current_balance:.2f}")
                        else:
                            st.error("❌ Insufficient balance")
                    else:
                        st.caption(f"Cost ≈ ${cost:.5f} (Test mode, no actual deduction)")
                    
                    st.markdown(answer)
                    st.session_state.messages.append({"role": "user", "content": prompt})
                    st.session_state.messages.append({"role": "assistant", "content": answer})

    elif function == "📊 Make PPT":
        st.subheader("📊 Make PPT")
        topic = st.text_input("PPT Topic")
        slides = st.number_input("Number of Slides", 5, 20, 10)
        if st.button("Generate PPT Outline"):
            with st.spinner("Generating PPT outline..."):
                response = completion(
                    model=f"openrouter/{model}",
                    messages=[{"role": "user", "content": f"Generate a detailed PPT outline about \"{topic}\" with {slides} slides. Each slide should have a clear title and 3-5 key points. Reply in English."}],
                    api_key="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",
                    temperature=0.7
                )
                answer = response.choices[0].message.content
                usage = response.usage
                cost = (usage.prompt_tokens * p["input"] + usage.completion_tokens * p["output"]) / 1000
                
                if is_db_user and cost > 0:
                    c.execute("""UPDATE users SET balance = balance - ? WHERE api_key = ? AND balance >= ?""", (cost, user_key, cost))
                    conn.commit()
                    if c.rowcount > 0:
                        c.execute("SELECT balance FROM users WHERE api_key=?", (user_key,))
                        current_balance = c.fetchone()[0]
                        st.success(f"✅ Deducted successfully! Cost: ${cost:.5f}, Remaining: ${current_balance:.2f}")
                    else:
                        st.error("❌ Insufficient balance")
                else:
                    st.caption(f"Cost ≈ ${cost:.5f} (Test mode)")
                
                st.markdown(answer)

    elif function == "🧠 Mind Map":
        st.subheader("🧠 Mind Map")
        topic = st.text_input("Mind Map Topic")
        if st.button("Generate Mind Map"):
            with st.spinner("Generating mind map..."):
                response = completion(
                    model=f"openrouter/{model}",
                    messages=[{"role": "user", "content": f"Generate a detailed mind map in Markdown format about \"{topic}\". Use hierarchical bullet points with clear structure. Reply in English."}],
                    api_key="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",
                    temperature=0.7
                )
                answer = response.choices[0].message.content
                usage = response.usage
                cost = (usage.prompt_tokens * p["input"] + usage.completion_tokens * p["output"]) / 1000
                
                if is_db_user and cost > 0:
                    c.execute("""UPDATE users SET balance = balance - ? WHERE api_key = ? AND balance >= ?""", (cost, user_key, cost))
                    conn.commit()
                    if c.rowcount > 0:
                        c.execute("SELECT balance FROM users WHERE api_key=?", (user_key,))
                        current_balance = c.fetchone()[0]
                        st.success(f"✅ Deducted successfully! Cost: ${cost:.5f}, Remaining: ${current_balance:.2f}")
                    else:
                        st.error("❌ Insufficient balance")
                else:
                    st.caption(f"Cost ≈ ${cost:.5f} (Test mode)")
                
                st.markdown(answer)

    elif function == "🌟 Horoscope":
        st.subheader("🌟 Horoscope")
        sign = st.text_input("Enter your zodiac sign (e.g. Aries)")
        if st.button("Get Today's Horoscope"):
            with st.spinner("Generating horoscope..."):
                response = completion(
                    model=f"openrouter/{model}",
                    messages=[{"role": "user", "content": f"Generate today's detailed horoscope for \"{sign}\", including love, career, wealth, and health aspects. Reply in English with a positive tone."}],
                    api_key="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",
                    temperature=0.7
                )
                answer = response.choices[0].message.content
                usage = response.usage
                cost = (usage.prompt_tokens * p["input"] + usage.completion_tokens * p["output"]) / 1000
                
                if is_db_user and cost > 0:
                    c.execute("""UPDATE users SET balance = balance - ? WHERE api_key = ? AND balance >= ?""", (cost, user_key, cost))
                    conn.commit()
                    if c.rowcount > 0:
                        c.execute("SELECT balance FROM users WHERE api_key=?", (user_key,))
                        current_balance = c.fetchone()[0]
                        st.success(f"✅ Deducted successfully! Cost: ${cost:.5f}, Remaining: ${current_balance:.2f}")
                    else:
                        st.error("❌ Insufficient balance")
                else:
                    st.caption(f"Cost ≈ ${cost:.5f} (Test mode)")
                
                st.markdown(answer)

    elif function == "🔀 MBTI Matching":
        st.subheader("🔀 MBTI Matching")
        type1 = st.text_input("First MBTI type (e.g. ENFP)")
        type2 = st.text_input("Second MBTI type (e.g. INTJ)")
        if st.button("Generate Compatibility Analysis"):
            with st.spinner("Analyzing compatibility..."):
                response = completion(
                    model=f"openrouter/{model}",
                    messages=[{"role": "user", "content": f"Analyze the compatibility between MBTI types \"{type1}\" and \"{type2}\" in love, friendship, and work. Explain strengths and weaknesses in detail. Reply in English."}],
                    api_key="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",
                    temperature=0.7
                )
                answer = response.choices[0].message.content
                usage = response.usage
                cost = (usage.prompt_tokens * p["input"] + usage.completion_tokens * p["output"]) / 1000
                
                if is_db_user and cost > 0:
                    c.execute("""UPDATE users SET balance = balance - ? WHERE api_key = ? AND balance >= ?""", (cost, user_key, cost))
                    conn.commit()
                    if c.rowcount > 0:
                        c.execute("SELECT balance FROM users WHERE api_key=?", (user_key,))
                        current_balance = c.fetchone()[0]
                        st.success(f"✅ Deducted successfully! Cost: ${cost:.5f}, Remaining: ${current_balance:.2f}")
                    else:
                        st.error("❌ Insufficient balance")
                else:
                    st.caption(f"Cost ≈ ${cost:.5f} (Test mode)")
                
                st.markdown(answer)

    elif function == "🖼️ Image Generation":
        st.subheader("🖼️ Image Generation")
        desc = st.text_input("Describe the image you want to generate")
        if st.button("Generate Prompt"):
            with st.spinner("Generating prompt..."):
                response = completion(
                    model=f"openrouter/{model}",
                    messages=[{"role": "user", "content": f"Create a detailed, professional English image prompt suitable for Flux / Stable Diffusion based on this description. Include style, lighting, details, and composition: {desc}"}],
                    api_key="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",
                    temperature=0.7
                )
                answer = response.choices[0].message.content
                usage = response.usage
                cost = (usage.prompt_tokens * p["input"] + usage.completion_tokens * p["output"]) / 1000
                
                if is_db_user and cost > 0:
                    c.execute("""UPDATE users SET balance = balance - ? WHERE api_key = ? AND balance >= ?""", (cost, user_key, cost))
                    conn.commit()
                    if c.rowcount > 0:
                        c.execute("SELECT balance FROM users WHERE api_key=?", (user_key,))
                        current_balance = c.fetchone()[0]
                        st.success(f"✅ Deducted successfully! Cost: ${cost:.5f}, Remaining: ${current_balance:.2f}")
                    else:
                        st.error("❌ Insufficient balance")
                else:
                    st.caption(f"Cost ≈ ${cost:.5f} (Test mode)")
                
                st.markdown(answer)

    elif function == "🔮 Fun Tarot":
        st.subheader("🔮 Fun Tarot")
        question = st.text_input("Your question or topic (leave empty for random)")
        if st.button("Draw Tarot Cards"):
            with st.spinner("Drawing cards..."):
                response = completion(
                    model=f"openrouter/{model}",
                    messages=[{"role": "user", "content": f"Perform a fun tarot reading. Question: \"{question or 'Random'}\". Draw 3 cards (Past, Present, Future) and give a detailed interpretation. Reply in English with a light and fun tone."}],
                    api_key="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",
                    temperature=0.7
                )
                answer = response.choices[0].message.content
                usage = response.usage
                cost = (usage.prompt_tokens * p["input"] + usage.completion_tokens * p["output"]) / 1000
                
                if is_db_user and cost > 0:
                    c.execute("""UPDATE users SET balance = balance - ? WHERE api_key = ? AND balance >= ?""", (cost, user_key, cost))
                    conn.commit()
                    if c.rowcount > 0:
                        c.execute("SELECT balance FROM users WHERE api_key=?", (user_key,))
                        current_balance = c.fetchone()[0]
                        st.success(f"✅ Deducted successfully! Cost: ${cost:.5f}, Remaining: ${current_balance:.2f}")
                    else:
                        st.error("❌ Insufficient balance")
                else:
                    st.caption(f"Cost ≈ ${cost:.5f} (Test mode)")
                
                st.markdown(answer)

    elif function == "📈 Daily Briefing":
        st.subheader("📈 Daily Briefing")
        topic = st.text_input("Briefing Topic (leave empty for general AI & Tech news)", value="Today's AI & Tech News")
        if st.button("Generate Daily Briefing"):
            with st.spinner("Generating briefing..."):
                response = completion(
                    model=f"openrouter/{model}",
                    messages=[{"role": "user", "content": f"Generate a clean, well-formatted daily briefing about \"{topic}\". Summarize key points, data, and trends. Reply in English."}],
                    api_key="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",
                    temperature=0.7
                )
                answer = response.choices[0].message.content
                usage = response.usage
                cost = (usage.prompt_tokens * p["input"] + usage.completion_tokens * p["output"]) / 1000
                
                if is_db_user and cost > 0:
                    c.execute("""UPDATE users SET balance = balance - ? WHERE api_key = ? AND balance >= ?""", (cost, user_key, cost))
                    conn.commit()
                    if c.rowcount > 0:
                        c.execute("SELECT balance FROM users WHERE api_key=?", (user_key,))
                        current_balance = c.fetchone()[0]
                        st.success(f"✅ Deducted successfully! Cost: ${cost:.5f}, Remaining: ${current_balance:.2f}")
                    else:
                        st.error("❌ Insufficient balance")
                else:
                    st.caption(f"Cost ≈ ${cost:.5f} (Test mode)")
                
                st.markdown(answer)

else:
    st.divider()
    st.subheader("🛟 Add Customer Service WeChat (Recommended)")
    st.write("For any questions, recharge, or new keys, scan to add customer service WeChat")
    
    col1, col2 = st.columns([1, 2])
    with col1:
        st.image(WECHAT_SERVICE_QR, caption="Scan to add customer service WeChat", width=220)
    with col2:
        st.info(f"**WeChat ID**: {YOUR_WECHAT}\n\nPlease remark 【AI Token】 after adding")

    st.divider()
    st.subheader("💰 Recharge Methods")
    col3, col4 = st.columns(2)
    with col3:
        st.image(ALIPAY_QR_URL, caption="Alipay QR Code", width=200)
    with col4:
        st.image(WECHAT_SERVICE_QR, caption="WeChat QR Code", width=200)

    st.info("After recharging, please send the transfer screenshot to customer service WeChat. I will add balance immediately.")

st.caption("Made with ❤️ for overseas users - Test Version")
