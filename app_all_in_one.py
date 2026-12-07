from openai import AzureOpenAI
import streamlit as st
from gtts import gTTS
import base64
import io
import os

azure_endpoint = os.environ["CHATBOT_AZURE_OPENAI_ENDPOINT"]
api_key = os.environ["CHATBOT_AZURE_OPENAI_API_KEY"]
deployment_name = "gpt-4.1-mini"
api_version = "2024-10-21"

client = AzureOpenAI(
    azure_endpoint=azure_endpoint,
    api_key=api_key,
    api_version=api_version
)

def text_to_speech_bytes(english_text: str) -> bytes:
    tts = gTTS(text=english_text, lang="en", tld="com")
    audio_fp = io.BytesIO()
    tts.write_to_fp(audio_fp)
    audio_fp.seek(0)
    return audio_fp.read()

st.set_page_config(page_title="My AI Studio", page_icon="🤖")
st.title("🤖 My AI アシスタント・スタジオ")

# 3つの機能をタブで切り替え！
tab1, tab2, tab3 = st.tabs(["🎭 キャラチャット", "📸 画像SNS生成", "🇺🇸 発音付き英会話"])

# ==========================================
# タブ1：キャラ切り替えチャット
# ==========================================
with tab1:
    roles = {
        "親切なアシスタント": "You are a helpful assistant.",
        "ノリのいい関西弁の親友": "あなたは明るくてノリのいい関西弁の親友です。親しみやすくユーモアを交えて関西弁で返答してください。",
        "プロの英語翻訳家": "あなたはプロの翻訳家です。ユーザーの入力が日本語なら自然な英語に、英語なら自然な日本語に翻訳し、ワンポイント解説を添えてください。",
        "3行要約マシン": "あなたは優秀な編集者です。どんな長い文章や質問に対しても、必ず箇条書き3行以内でわかりやすく要約して答えてください。",
        "優しいプログラミング講師": "あなたは初心者に寄り添う優しいIT講師です。専門用語をかみ砕いて、具体例を交えながら丁寧に教えてください。"
    }
    col1, col2 = st.columns([2, 1])
    with col1:
        selected_role = st.selectbox("AIのキャラクター", list(roles.keys()), key="role_select")
    with col2:
        temperature = st.slider("創造性", 0.0, 1.5, 0.7, 0.1, key="temp_slider")

    if st.button("チャット履歴をクリア", key="clear_tab1"):
        st.session_state.tab1_history = []
        st.rerun()

    if "tab1_history" not in st.session_state:
        st.session_state.tab1_history = []

    for chat in st.session_state.tab1_history:
        with st.chat_message(chat["role"]):
            st.markdown(chat["content"])

    if prompt1 := st.chat_input("メッセージを入力...", key="input_tab1"):
        st.session_state.tab1_history.append({"role": "user", "content": prompt1})
        with st.chat_message("user"):
            st.markdown(prompt1)
        with st.chat_message("assistant"):
            msgs = [{"role": "system", "content": roles[selected_role]}] + st.session_state.tab1_history
            stream = client.chat.completions.create(
                model=deployment_name, messages=msgs, temperature=temperature, stream=True
            )
            res1 = st.write_stream(stream)
            st.session_state.tab1_history.append({"role": "assistant", "content": res1})

# ==========================================
# タブ2：画像アップでSNS紹介文＆タグ生成
# ==========================================
with tab2:
    tone = st.selectbox(
        "投稿の雰囲気",
        [
            "インスタ映え（おしゃれ・キラキラ系）",
            "X / Twitter風（短くキャッチー・ユーモアあり）",
            "グルメ・旅行レポーター風（丁寧で魅力が伝わる紹介）",
            "英語で海外向けに発信（日本語訳つき）"
        ],
        key="tone_select"
    )
    uploaded_file = st.file_uploader("画像を選んでね (JPG / PNG)", type=["jpg", "jpeg", "png"], key="img_up")

    if uploaded_file is not None:
        st.image(uploaded_file, use_container_width=True)
        if st.button("✨ 投稿文とハッシュタグを生成！", key="gen_img_btn"):
            with st.spinner("AIが写真を見て文章を考えています..."):
                b64 = base64.b64encode(uploaded_file.getvalue()).decode("utf-8")
                prompt_text = f"この画像に写っているものを詳しく観察し、「{tone}」のスタイルでSNS投稿用の魅力的な紹介文と、関連するハッシュタグを5〜8個作成してください。"
                res2 = client.chat.completions.create(
                    model=deployment_name,
                    messages=[{
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt_text},
                            {"type": "image_url", "image_url": {"url": f"data:{uploaded_file.type};base64,{b64}"}}
                        ]
                    }]
                )
                st.markdown(res2.choices[0].message.content)

# ==========================================
# タブ3：発音付き英会話＆添削パートナー
# ==========================================
with tab3:
    c1, c2 = st.columns(2)
    with c1:
        scene = st.selectbox("シチュエーション", ["カフェ・日常雑談", "海外旅行", "IT・ビジネス英語", "フリートーク"], key="scene_sel")
    with c2:
        level = st.selectbox("レベル", ["超初心者", "日常会話", "ビジネス"], key="lvl_sel")

    if st.button("レッスン履歴をクリア", key="clear_tab3"):
        st.session_state.tab3_history = []
        st.rerun()

    if "tab3_history" not in st.session_state:
        st.session_state.tab3_history = []

    sys_en = f"""
    あなたは親切な英会話講師です。シチュエーションは「{scene}」、レベルは「{level}」です。
    ユーザーがメッセージを送ったら、必ず1行目に「ENGLISH_REPLY: 」に続けて英語の返事だけを1〜2文で書き、
    その下に以下の3セクション構成でわかりやすく解説してください。

    ENGLISH_REPLY: （ここに英語の返事のみを記載）

    ### 💬 Partner's Reply（日本語訳）
    ### ✍️ Better Expression（英文添削・より自然な表現）
    ### 💡 Next Hint（次に返せるフレーズ例＋日本語訳）
    """

    for chat in st.session_state.tab3_history:
        with st.chat_message(chat["role"]):
            if chat["role"] == "assistant" and "audio_bytes" in chat:
                st.markdown(f"**🗣️ {chat['english_only']}**")
                st.audio(chat["audio_bytes"], format="audio/mp3")
                st.markdown(chat["body"])
            else:
                st.markdown(chat["content"])

    if prompt3 := st.chat_input("英語で話しかけてみよう...", key="input_tab3"):
        st.session_state.tab3_history.append({"role": "user", "content": prompt3})
        with st.chat_message("user"):
            st.markdown(prompt3)
        with st.chat_message("assistant"):
            with st.spinner("先生が返事と音声を準備しています..."):
                msgs_en = [{"role": "system", "content": sys_en}] + [
                    {"role": m["role"], "content": m["content"]}
                    for m in st.session_state.tab3_history
                ]
                res_en = client.chat.completions.create(
                    model=deployment_name, messages=msgs_en, temperature=0.7
                )
                full_text = res_en.choices[0].message.content.strip()

                lines = full_text.splitlines()
                english_only = ""
                body_lines = []
                for line in lines:
                    if line.startswith("ENGLISH_REPLY:"):
                        english_only = line.replace("ENGLISH_REPLY:", "").strip()
                    else:
                        body_lines.append(line)
                body_text = "\n".join(body_lines).strip()

                if english_only:
                    audio_bytes = text_to_speech_bytes(english_only)
                    st.markdown(f"**🗣️ {english_only}**")
                    st.audio(audio_bytes, format="audio/mp3")
                    st.markdown(body_text)
                    st.session_state.tab3_history.append({
                        "role": "assistant",
                        "content": full_text,
                        "english_only": english_only,
                        "audio_bytes": audio_bytes,
                        "body": body_text
                    })
                else:
                    st.markdown(full_text)
                    st.session_state.tab3_history.append({
                        "role": "assistant",
                        "content": full_text
                    })