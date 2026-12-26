import streamlit as st
import requests
import streamlit.components.v1 as components
import json

# Page configuration
st.set_page_config(
    page_title="Language Translator",
    page_icon="🌍",
    layout="centered"
)

# Custom styling
st.markdown("""
<style>
.main {
    background-color: #f8f9fc;
}
.title {
    text-align: center;
    color: #5146a5;
    font-size: 38px;
    font-weight: bold;
}
.subtitle {
    text-align: center;
    color: #777;
    font-size: 16px;
}
.stButton > button {
    border-radius: 10px;
    font-weight: bold;
    min-height: 42px;
}
.result-box {
    background-color: #eef0ff;
    padding: 18px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

# Available languages
languages = {
    "English": "en",
    "Hindi": "hi",
    "Marathi": "mr",
    "Japanese": "ja",
    "French": "fr",
    "German": "de",
    "Spanish": "es",
    "Chinese": "zh",
    "Korean": "ko",
    "Arabic": "ar"
}

# Initialize session state
if "history" not in st.session_state:
    st.session_state.history = []

if "translated_text" not in st.session_state:
    st.session_state.translated_text = ""

if "last_input" not in st.session_state:
    st.session_state.last_input = ""

# Swap language function
def swap_languages():
    source = st.session_state.source_language
    target = st.session_state.target_language

    st.session_state.source_language = target
    st.session_state.target_language = source

# Translation function
def translate_text(text, source, target):

    url = "https://api.mymemory.translated.net/get"

    params = {
        "q": text,
        "langpair": f"{source}|{target}"
    }

    response = requests.get(
        url,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    if data.get("responseStatus") != 200:
        raise Exception(
            data.get("responseDetails", "Translation failed")
        )

    return data["responseData"]["translatedText"]


# Application heading
st.markdown(
    '<div class="title">🌍 Language Translator</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Break language barriers with easy translation.</div>',
    unsafe_allow_html=True
)

st.write("")

# Language selection
col1, col2 = st.columns(2)

with col1:
    st.selectbox(
        "Translate From",
        list(languages.keys()),
        key="source_language"
    )

with col2:
    st.selectbox(
        "Translate To",
        list(languages.keys()),
        index=2,
        key="target_language"
    )

# Swap button
st.button(
    "⇄ Swap Languages",
    on_click=swap_languages,
    use_container_width=True
)

st.divider()

# Text input
input_text = st.text_area(
    "Enter Your Text",
    placeholder="Type or paste your text here...",
    height=150
)

# Translate button
if st.button("🌐 Translate Now", use_container_width=True):

    source = st.session_state.source_language
    target = st.session_state.target_language

    if not input_text.strip():
        st.warning("Please enter some text.")

    elif source == target:
        st.warning("Please select different languages.")

    else:
        try:
            with st.spinner("Translating your text..."):

                result = translate_text(
                    input_text,
                    languages[source],
                    languages[target]
                )

            st.session_state.translated_text = result
            st.session_state.last_input = input_text

            st.session_state.history.insert(0, {
                "input": input_text,
                "output": result,
                "source": source,
                "target": target
            })

            st.success("Translation completed successfully!")

        except requests.RequestException:
            st.error("Network error. Please check your internet.")

        except Exception as error:
            st.error(f"Translation error: {error}")


# Display translation
if st.session_state.translated_text:

    st.subheader("📝 Translated Text")

    st.text_area(
        "Translation Result",
        value=st.session_state.translated_text,
        height=150,
        disabled=True
    )

    # Native copy button provided by Streamlit
    st.caption("Use the copy icon on the translated text below.")
    st.code(st.session_state.translated_text)

    # Text-to-speech
    speech_text = json.dumps(
        st.session_state.translated_text,
        ensure_ascii=False
    ).replace("</", "<\\/")

    target_code = languages[
        st.session_state.target_language
    ]

    speech_code = json.dumps(target_code)

    components.html(
        f"""
        <button onclick="speakText()"
        style="padding:10px 18px; border:0;
        border-radius:8px; background:#5146a5;
        color:white; cursor:pointer; font-size:15px;">
        🔊 Listen to Translation
        </button>

        <button onclick="window.speechSynthesis.cancel()"
        style="padding:10px 18px; border:1px solid #aaa;
        border-radius:8px; background:white;
        cursor:pointer; font-size:15px;">
        ⏹ Stop
        </button>

        <script>
        const translatedText = {speech_text};
        const language = {speech_code};

        function speakText() {{
            window.speechSynthesis.cancel();

            const speech = new SpeechSynthesisUtterance(
                translatedText
            );

            speech.lang = language;
            window.speechSynthesis.speak(speech);
        }}
        </script>
        """,
        height=65
    )

# Translation history
st.divider()

with st.expander("📚 Translation History"):

    if st.session_state.history:

        for index, item in enumerate(
            st.session_state.history,
            start=1
        ):
            st.markdown(f"**Translation {index}**")
            st.write(
                f"{item['source']} → {item['target']}"
            )
            st.write("Input:", item["input"])
            st.write("Output:", item["output"])
            st.divider()

        if st.button("Clear History"):
            st.session_state.history = []
            st.rerun()

    else:
        st.info("No translation history available yet.")

# Footer
st.markdown("---")
st.markdown(
    "<center>Made with ❤️ | CodeAlpha AI Internship</center>",
    unsafe_allow_html=True
)