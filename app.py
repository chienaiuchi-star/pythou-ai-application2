import streamlit as st
import google.generativeai as genai
import os
import html
from dotenv import load_dotenv
from prompts import (
    BLOG_PROMPT, EMAIL_REPLY_PROMPT, SUMMARIZE_PROMPT,
    SNS_PROMPT, PROOFREAD_PROMPT, TITLE_PROMPT, TRANSLATE_PROMPT,
)

load_dotenv()

# ─── ページ設定 ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI ライティングツール",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── カスタム CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .tool-header {
        font-size: 1.6rem;
        font-weight: 700;
        margin-bottom: 0.2rem;
    }
    .tool-description {
        color: #6b7280;
        margin-bottom: 1.5rem;
        font-size: 0.95rem;
    }
    .result-box {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        white-space: pre-wrap;
        font-size: 0.95rem;
        line-height: 1.7;
    }
    .stButton > button {
        background-color: #6366f1;
        color: white;
        border: none;
        border-radius: 6px;
        padding: 0.5rem 1.5rem;
        font-weight: 600;
        width: 100%;
    }
    .stButton > button:hover {
        background-color: #4f46e5;
    }
</style>
""", unsafe_allow_html=True)


# ─── Gemini 設定 ───────────────────────────────────────────────────────────────
def get_model():
    api_key = st.session_state.get("api_key") or os.getenv("GEMINI_API_KEY", "")
    if not api_key:
        return None
    genai.configure(api_key=api_key)
    return genai.GenerativeModel("gemini-2.5-flash")


def generate(prompt: str) -> str:
    model = get_model()
    if model is None:
        st.error("Gemini API キーを設定してください（サイドバー）。")
        return ""
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        st.error(f"生成エラー: {e}")
        return ""


# ─── サイドバー ────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("✍️ AI ライティングツール")
    st.markdown("---")

    api_key_input = st.text_input(
        "🔑 Gemini API Key",
        value=os.getenv("GEMINI_API_KEY", ""),
        type="password",
        help=".env ファイルに GEMINI_API_KEY を設定するか、ここに直接入力してください。",
    )
    if api_key_input:
        st.session_state["api_key"] = api_key_input

    st.markdown("---")
    st.markdown("**ツールを選択**")

    tools = {
        "📝 ブログ記事執筆": "blog",
        "📧 メール返信文生成": "email",
        "📋 文章要約": "summary",
        "📱 SNS 投稿文生成": "sns",
        "✏️ 文章校正・リライト": "proofread",
        "💡 タイトル生成": "title",
        "🌐 翻訳": "translate",
    }

    selected_tool = st.radio(
        label="tool",
        options=list(tools.keys()),
        label_visibility="collapsed",
    )
    current_tool = tools[selected_tool]

    st.markdown("---")
    st.caption("Powered by Google Gemini")


# ─── ツール画面 ────────────────────────────────────────────────────────────────

# ── ブログ記事執筆 ──
if current_tool == "blog":
    st.markdown('<div class="tool-header">📝 ブログ記事執筆</div>', unsafe_allow_html=True)
    st.markdown('<div class="tool-description">テーマやキーワードを入力するだけで、SEOを意識したブログ記事を生成します。</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1])
    with col1:
        topic = st.text_input("テーマ *", placeholder="例: 在宅ワークの生産性を上げる方法")
        keywords = st.text_input("キーワード（カンマ区切り）", placeholder="例: 在宅ワーク, 生産性, 集中力")
        tone = st.selectbox("文体・トーン", ["親しみやすい・カジュアル", "丁寧・フォーマル", "専門的・権威的", "楽しい・エンタメ系"])
    with col2:
        length = st.selectbox("文字数の目安", ["800〜1,200文字（短め）", "1,500〜2,000文字（標準）", "2,500〜3,000文字（長め）", "3,500文字以上（詳細）"])
        notes = st.text_area("追加要望・補足", placeholder="例: 具体的な事例を入れてほしい、初心者向けにわかりやすく", height=100)

    if st.button("ブログ記事を生成する", key="blog_gen"):
        if not topic:
            st.warning("テーマを入力してください。")
        else:
            with st.spinner("記事を生成中..."):
                prompt = BLOG_PROMPT.format(
                    topic=topic, keywords=keywords or "なし",
                    tone=tone, length=length, notes=notes or "なし",
                )
                result = generate(prompt)
            if result:
                st.success("生成完了！")
                st.markdown("### 生成されたブログ記事")
                st.markdown(result)
                st.download_button("📥 テキストをダウンロード", result, file_name="blog_article.txt", mime="text/plain")


# ── メール返信文生成 ──
elif current_tool == "email":
    st.markdown('<div class="tool-header">📧 メール返信文生成</div>', unsafe_allow_html=True)
    st.markdown('<div class="tool-description">受信したメールと返信の意図を入力すると、適切な返信メールを作成します。</div>', unsafe_allow_html=True)

    original_email = st.text_area("受信したメール *", placeholder="ここに受信メールの本文を貼り付けてください", height=180)

    col1, col2 = st.columns([1, 1])
    with col1:
        reply_intent = st.text_area("返信の意図・伝えたい内容 *", placeholder="例: 来週火曜日の打ち合わせを承諾したい。場所はオフィスを希望。", height=120)
    with col2:
        sender_name = st.text_input("自分の名前・署名", placeholder="例: 山田 太郎 / 株式会社〇〇")
        tone = st.selectbox("文体・トーン", ["丁寧・ビジネス標準", "カジュアル・親しみやすい", "フォーマル・堅め", "簡潔・シンプル"])

    if st.button("返信メールを生成する", key="email_gen"):
        if not original_email or not reply_intent:
            st.warning("受信メールと返信の意図を入力してください。")
        else:
            with st.spinner("メールを生成中..."):
                prompt = EMAIL_REPLY_PROMPT.format(
                    original_email=original_email,
                    reply_intent=reply_intent,
                    sender_name=sender_name or "（名前未設定）",
                    tone=tone,
                )
                result = generate(prompt)
            if result:
                st.success("生成完了！")
                st.markdown("### 生成されたメール返信文")
                st.markdown(f'<div class="result-box">{html.escape(result)}</div>', unsafe_allow_html=True)
                st.download_button("📥 テキストをダウンロード", result, file_name="email_reply.txt", mime="text/plain")


# ── 文章要約 ──
elif current_tool == "summary":
    st.markdown('<div class="tool-header">📋 文章要約</div>', unsafe_allow_html=True)
    st.markdown('<div class="tool-description">長い文章を指定のスタイルと長さで要約します。</div>', unsafe_allow_html=True)

    text = st.text_area("要約したい文章 *", placeholder="ここに要約したいテキストを貼り付けてください", height=250)

    col1, col2 = st.columns([1, 1])
    with col1:
        summary_type = st.selectbox(
            "要約スタイル",
            ["簡潔に要約（ポイントを絞って）", "箇条書きで要約", "3行で要約", "詳細な要約（全体の流れを保持）"],
        )
    with col2:
        length = st.selectbox("要約後の長さの目安", ["100〜150文字", "200〜300文字", "400〜500文字", "自動（内容に適した長さ）"])

    if st.button("要約する", key="summary_gen"):
        if not text:
            st.warning("要約したい文章を入力してください。")
        else:
            with st.spinner("要約中..."):
                prompt = SUMMARIZE_PROMPT.format(text=text, summary_type=summary_type, length=length)
                result = generate(prompt)
            if result:
                st.success("要約完了！")
                st.markdown("### 要約結果")
                st.markdown(f'<div class="result-box">{html.escape(result)}</div>', unsafe_allow_html=True)
                original_chars = len(text)
                result_chars = len(result)
                col_a, col_b, col_c = st.columns(3)
                col_a.metric("元の文字数", f"{original_chars:,} 文字")
                col_b.metric("要約後の文字数", f"{result_chars:,} 文字")
                col_c.metric("圧縮率", f"{result_chars / original_chars * 100:.1f}%")
                st.download_button("📥 テキストをダウンロード", result, file_name="summary.txt", mime="text/plain")


# ── SNS 投稿文生成 ──
elif current_tool == "sns":
    st.markdown('<div class="tool-header">📱 SNS 投稿文生成</div>', unsafe_allow_html=True)
    st.markdown('<div class="tool-description">各SNSプラットフォームに最適化された投稿文を生成します。</div>', unsafe_allow_html=True)

    platform_map = {
        "X（旧Twitter）": "X（旧Twitter）。140文字以内（日本語）。簡潔でインパクト重視。",
        "Instagram": "Instagram。絵文字を適度に使い、ハッシュタグを末尾にまとめる。感情を引き出す表現。",
        "LinkedIn": "LinkedIn。プロフェッショナルなトーン。ビジネス価値・洞察を重視。",
        "Facebook": "Facebook。友好的・親しみやすいトーン。ストーリー性を持たせる。",
        "note": "note。読み応えのある文章。読者に価値を届けることを意識。",
    }

    col1, col2 = st.columns([1, 1])
    with col1:
        topic = st.text_area("投稿内容・テーマ *", placeholder="例: 新しいカフェをオープンしました。コーヒーにこだわり、落ち着いた空間です。", height=120)
        platform = st.selectbox("プラットフォーム", list(platform_map.keys()))
    with col2:
        tone = st.selectbox("文体・トーン", ["カジュアル・親しみやすい", "プロフェッショナル", "楽しい・ポップ", "感動的・エモーショナル", "情報提供・教育的"])
        hashtags = st.text_input("ハッシュタグ（カンマ区切り）", placeholder="例: カフェ, コーヒー好き, 新店オープン")

    if st.button("投稿文を生成する", key="sns_gen"):
        if not topic:
            st.warning("投稿内容・テーマを入力してください。")
        else:
            with st.spinner("投稿文を生成中..."):
                prompt = SNS_PROMPT.format(
                    topic=topic,
                    platform=platform,
                    tone=tone,
                    hashtags=hashtags or "なし",
                    platform_specific=platform_map[platform],
                )
                result = generate(prompt)
            if result:
                st.success("生成完了！")
                st.markdown("### 生成された投稿文")
                st.markdown(f'<div class="result-box">{html.escape(result)}</div>', unsafe_allow_html=True)
                st.download_button("📥 テキストをダウンロード", result, file_name="sns_post.txt", mime="text/plain")


# ── 文章校正・リライト ──
elif current_tool == "proofread":
    st.markdown('<div class="tool-header">✏️ 文章校正・リライト</div>', unsafe_allow_html=True)
    st.markdown('<div class="tool-description">文章の誤りを修正したり、目的に合わせてリライトします。</div>', unsafe_allow_html=True)

    text = st.text_area("改善したい文章 *", placeholder="ここに文章を入力してください", height=220)
    improvement_type = st.selectbox(
        "改善の種類",
        [
            "誤字脱字・文法の修正",
            "読みやすく・わかりやすくリライト",
            "よりフォーマル・ビジネス向けにリライト",
            "よりカジュアル・親しみやすくリライト",
            "より説得力・インパクトのある文章にリライト",
            "冗長な部分を削除してコンパクトにリライト",
        ],
    )

    if st.button("文章を改善する", key="proofread_gen"):
        if not text:
            st.warning("改善したい文章を入力してください。")
        else:
            with st.spinner("文章を改善中..."):
                prompt = PROOFREAD_PROMPT.format(text=text, improvement_type=improvement_type)
                result = generate(prompt)
            if result:
                st.success("改善完了！")
                st.markdown("### 改善結果")
                st.markdown(result)
                st.download_button("📥 テキストをダウンロード", result, file_name="proofread_result.txt", mime="text/plain")


# ── タイトル生成 ──
elif current_tool == "title":
    st.markdown('<div class="tool-header">💡 タイトル生成</div>', unsafe_allow_html=True)
    st.markdown('<div class="tool-description">記事・動画・資料などのタイトル案を複数提案します。</div>', unsafe_allow_html=True)

    topic = st.text_area("内容・テーマ *", placeholder="例: 初心者でもできるPython入門。プログラミング未経験からWebアプリを作るまでの手順を解説。", height=120)

    col1, col2 = st.columns([1, 1])
    with col1:
        usage = st.selectbox("用途", ["ブログ記事", "YouTube動画", "SNS投稿", "プレゼン資料", "メルマガ・ニュースレター", "書籍・電子書籍"])
    with col2:
        count = st.slider("提案する数", min_value=3, max_value=10, value=5)

    if st.button("タイトルを生成する", key="title_gen"):
        if not topic:
            st.warning("内容・テーマを入力してください。")
        else:
            with st.spinner("タイトルを生成中..."):
                prompt = TITLE_PROMPT.format(topic=topic, usage=usage, count=count)
                result = generate(prompt)
            if result:
                st.success("生成完了！")
                st.markdown("### タイトル候補")
                st.markdown(result)
                st.download_button("📥 テキストをダウンロード", result, file_name="titles.txt", mime="text/plain")


# ── 翻訳 ──
elif current_tool == "translate":
    st.markdown('<div class="tool-header">🌐 翻訳</div>', unsafe_allow_html=True)
    st.markdown('<div class="tool-description">自然で流暢な翻訳を生成します。直訳ではなくネイティブな表現を心がけます。</div>', unsafe_allow_html=True)

    text = st.text_area("翻訳したい文章 *", placeholder="ここに翻訳したいテキストを入力してください", height=200)

    col1, col2 = st.columns([1, 1])
    with col1:
        target_language = st.selectbox(
            "翻訳先の言語",
            ["英語", "日本語", "中国語（簡体字）", "中国語（繁体字）", "韓国語", "フランス語", "ドイツ語", "スペイン語", "イタリア語", "ポルトガル語"],
        )
    with col2:
        style = st.selectbox("翻訳スタイル", ["自然・読みやすい翻訳", "フォーマル・ビジネス向け", "カジュアル・口語的", "直訳に近い（忠実）"])

    if st.button("翻訳する", key="translate_gen"):
        if not text:
            st.warning("翻訳したい文章を入力してください。")
        else:
            with st.spinner("翻訳中..."):
                prompt = TRANSLATE_PROMPT.format(
                    text=text,
                    target_language=f"{target_language}（{style}）",
                )
                result = generate(prompt)
            if result:
                st.success("翻訳完了！")
                col_orig, col_trans = st.columns(2)
                with col_orig:
                    st.markdown("**原文**")
                    st.markdown(f'<div class="result-box">{html.escape(text)}</div>', unsafe_allow_html=True)
                with col_trans:
                    st.markdown(f"**翻訳（{target_language}）**")
                    st.markdown(f'<div class="result-box">{html.escape(result)}</div>', unsafe_allow_html=True)
                st.download_button("📥 翻訳結果をダウンロード", result, file_name="translation.txt", mime="text/plain")
