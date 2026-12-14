"""AI Outfit Vision Studio — browser edition, by Heeba Charaniya."""
import hmac
import html
import io
import os
import time

import streamlit as st
from ai_engine import ACCESSORIES, GARMENTS, OCCASIONS, STYLES, SWATCH_PALETTE, OutfitAIEngine

st.set_page_config(page_title="AI Outfit Vision Studio", page_icon="✦", layout="wide")

# Native Streamlit buttons retain keyboard access; CSS supplies real colored circles.
colors = {item['name']: item for item in SWATCH_PALETTE}
if 'studio_color' not in st.session_state:
    st.session_state.studio_color = SWATCH_PALETTE[0]['name']
def choose_color(name):
    st.session_state.studio_color = name

swatch_rules = []
for i, item in enumerate(SWATCH_PALETTE):
    selector = f'.st-key-swatch_{i} button'
    active = st.session_state.studio_color == item['name']
    ring = 'outline:2px solid #7E57C2;outline-offset:3px;' if active else ''
    check = '✓' if active else ''
    ink = '#542078' if item['name'] in ('Pearl Ivory', 'Lavender Mist') else '#FFFFFF'
    swatch_rules.append(f"""{selector} {{background:transparent!important;border:0!important;box-shadow:none!important;}}
    {selector}::before {{content:'{check}';display:grid;place-items:center;width:30px;height:30px;flex:none;border-radius:50%;border:1px solid #c8b9d6;background:{item['hex']};color:{ink};font-size:18px;font-weight:700;{ring}}}""")
swatch_css = '\n'.join(swatch_rules)
st.html('''<style>
.stApp {background: #faf8f5; color: #2b2236;}
[data-testid="stHeader"] {background: #faf8f5;}
.block-container {max-width: 1580px; padding: 1.35rem 2rem .65rem;}
[data-testid="stVerticalBlock"] {gap: .42rem;}
h1,h2,h3 {font-family: Georgia, 'Times New Roman', serif !important; color:#42225e !important;}
[data-testid="stHeading"] h2,[data-testid="stHeading"] h3 {padding-top:.1rem; padding-bottom:.15rem;}
[data-testid="stCaptionContainer"] p {color:#70627e;}
[data-testid="stVerticalBlockBorderWrapper"], [data-testid="stVerticalBlock"][style*="border"] {border-radius:16px;}
.stButton button[kind="primary"] {background: linear-gradient(105deg,#8a48be,#542078);color:white;border:0;min-height:2.8rem;border-radius:10px;}
.stButton button[kind="primary"] p {color:white !important;font-weight:650;}
[data-testid="stSelectbox"] [data-baseweb="select"] > div {background:#fff;border-color:#d8c7e8;min-height:2.5rem;}
.studio-hero {text-align:center;position:relative;overflow:hidden;padding:.65rem .7rem .75rem;border-radius:18px;background:radial-gradient(ellipse at 3% 0%,#e7d8ef 0%,transparent 48%),radial-gradient(ellipse at 97% 10%,#e7d8ef 0%,transparent 45%),linear-gradient(125deg,#fbf7f5,#f7f0fa 48%,#fffaf5);border:1px solid #e5def0;}
.studio-kicker {font-size:.7rem;font-weight:700;letter-spacing:.19em;color:#8048a8;}
.studio-title {font-family:Georgia,serif;font-size:clamp(1.8rem,3.1vw,2.8rem);line-height:1.06;color:#42225e;margin:.35rem 0 .45rem;}
.studio-deck {font-size:1rem;color:#59436d;margin-bottom:.65rem;}
.studio-credits {display:flex;flex-wrap:wrap;justify-content:center;gap:.45rem;}
.studio-chip {display:inline-block;border:1px solid #dac6e8;border-radius:99px;background:#f5eaf8;padding:.3rem .75rem;font-size:.78rem;color:#542e70;}
.section-title {font: bold 1.65rem Georgia,serif;color:#42225e;margin:0;}
.section-sub {color:#70627e;font-size:.83rem;margin:.18rem 0 .55rem;}
.swatch-note {font-size:.78rem;color:#70627e;padding:.15rem 0;}
.look-card {background:#f4ebf7;border:1px solid #e7d9ed;border-radius:13px;padding:.6rem .75rem;margin-bottom:.3rem;}
.look-card h3 {font-style:italic;font-size:1.3rem;margin:0 0 .5rem;padding:0;}
.look-line {font-size:.85rem;color:#432b58;margin:.3rem 0;overflow-wrap:anywhere;}
.look-line b {color:#542e70;}
.tag {display:inline-block;padding:.22rem .56rem;border:1px solid #dcc8e9;border-radius:99px;margin:.15rem .2rem .15rem 0;font-size:.73rem;color:#542e70;background:#faf5fb;}
.runway-empty {min-height:300px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;padding:1.3rem;border:1px dashed #cdb6e0;border-radius:14px;background:linear-gradient(145deg,#f7eefb,#fffaf4);color:#574469;}
.runway-empty .mark {font-size:3rem;color:#9678bd;}
.runway-empty strong {font-family:Georgia,serif;font-size:1.45rem;}
[data-testid="stImage"] img {border-radius:12px;}
@media(max-width:700px){.block-container{padding-left:.9rem;padding-right:.9rem;}.studio-hero{padding:.9rem .4rem;}.studio-deck{font-size:.85rem;}}

.studio-hero {isolation:isolate;margin-bottom:.65rem;background:radial-gradient(ellipse at 0% 0%,#e6d5f0 0%,transparent 45%),radial-gradient(ellipse at 100% 0%,#eadbf2 0%,transparent 45%),linear-gradient(165deg,#faf6f8 0%,#fffaf6 23%,#ede1f1 33%,#faf5f9 46%,#fffaf5 65%,#f1e5f4 79%,#faf7f4 100%);}
.studio-hero > div {position:relative;z-index:1;}
.botanical {position:absolute;width:145px;height:145px;left:0;bottom:-15px;pointer-events:none;opacity:.65;z-index:0;}
.botanical.right {left:auto;right:0;transform:scaleX(-1);}
.st-key-styling, .st-key-runway {border-radius:16px!important;}
.st-key-styling [data-testid="stHorizontalBlock"] {gap:.45rem;align-items:center;}
.studio-field {font-size:.84rem;font-weight:650;color:#432b58;line-height:1.2;}
[class*="st-key-swatch_"] button {display:flex!important;flex-direction:column!important;gap:.3rem!important;min-height:64px!important;padding:.28rem .1rem!important;justify-content:center!important;align-items:center!important;}
[class*="st-key-swatch_"] button p {font-size:.72rem!important;line-height:1.15!important;text-align:center!important;white-space:normal!important;}
[class*="st-key-swatch_"] button:focus-visible {outline:2px solid #542078!important;outline-offset:2px;}
.st-key-runway [data-testid="stImage"] img {max-height:clamp(280px,52vh,570px);object-fit:contain;object-position:center;}
.studio-success {font-size:.78rem;color:#35613c;background:#eef4eb;border:1px solid #d3e3d1;border-radius:30px;padding:.3rem .65rem;display:inline-block;margin:.1rem 0 .25rem;}
@media(max-width:700px){.botanical{width:75px;height:90px;opacity:.35;}.studio-hero{margin-bottom:.35rem;} .st-key-runway [data-testid="stImage"] img{max-height:unset;} }
'''+swatch_css+'</style>')

st.markdown('''<div class="studio-hero"><svg class="botanical left" viewBox="0 0 150 150" aria-hidden="true" xmlns="http://www.w3.org/2000/svg"><g fill="none" stroke="#8c9477" stroke-width="1.5"><path d="M1 150 Q35 91 106 18 M1 150 Q43 115 133 81 M1 150 Q25 95 30 33"/></g><g transform="translate(43 92) rotate(43)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(55 79) rotate(43)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(67 66) rotate(43)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(79 53) rotate(43)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(91 40) rotate(43)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(103 27) rotate(43)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(53 120) rotate(68)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(70 111) rotate(68)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(87 103) rotate(68)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(105 94) rotate(68)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(122 85) rotate(68)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(24 90) rotate(12)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(27 76) rotate(12)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(29 62) rotate(12)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(31 48) rotate(12)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(32 35) rotate(12)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g></svg><svg class="botanical right" viewBox="0 0 150 150" aria-hidden="true" xmlns="http://www.w3.org/2000/svg"><g fill="none" stroke="#8c9477" stroke-width="1.5"><path d="M1 150 Q35 91 106 18 M1 150 Q43 115 133 81 M1 150 Q25 95 30 33"/></g><g transform="translate(43 92) rotate(43)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(55 79) rotate(43)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(67 66) rotate(43)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(79 53) rotate(43)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(91 40) rotate(43)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(103 27) rotate(43)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(53 120) rotate(68)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(70 111) rotate(68)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(87 103) rotate(68)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(105 94) rotate(68)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(122 85) rotate(68)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(24 90) rotate(12)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(27 76) rotate(12)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(29 62) rotate(12)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(31 48) rotate(12)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g><g transform="translate(32 35) rotate(12)"><ellipse cx="-4" cy="0" rx="3.5" ry="7" fill="#ab87ca" transform="rotate(-32 -4 0)"/><ellipse cx="4" cy="-4" rx="3.5" ry="7" fill="#906ab6" transform="rotate(28 4 -4)"/></g></svg><div class="studio-kicker">THE DIGITAL ATELIER &nbsp; / &nbsp; AI FASHION</div>
<div class="studio-title">AI Outfit Vision Studio ✧</div><div class="studio-deck">Style your imagination. Create a personalized fashion editorial in seconds.</div>
<div class="studio-credits"><span class="studio-chip">Created by Heeba Charaniya</span><span class="studio-chip">✦ Powered by FLUX.1 Schnell &amp; Cloudflare Workers AI</span></div></div>''',unsafe_allow_html=True)

# Access code is optional for local testing. Configure it in hosting secrets before deployment.
passcode = os.environ.get('STUDIO_ACCESS_CODE','')
if passcode and not st.session_state.get('studio_authorized',False):
    with st.form('studio_access'):
        st.subheader('Private studio preview')
        entered = st.text_input('Access code',type='password')
        if st.form_submit_button('Enter studio'):
            if hmac.compare_digest(entered.encode(),passcode.encode()):
                st.session_state.studio_authorized = True
                st.rerun()
            else:
                st.error('Incorrect access code.')
    st.stop()
ready = all(OutfitAIEngine.get_credentials())
if not ready:
    st.warning('Image generation is not configured. You can still explore the styling controls.')

controls, runway = st.columns([.92,1.28],gap='medium')
with controls:
    with st.container(border=True, key="styling"):
        st.markdown('<div class="section-title">✧ Curate Your Look</div><div class="section-sub">Choose your style preferences and let AI bring it to life.</div>',unsafe_allow_html=True)
        def compact_select(label, options, index, key):
            label_col, input_col = st.columns([1, 2], gap='small')
            with label_col:
                st.markdown(f'<div class="studio-field">{html.escape(label)}</div>', unsafe_allow_html=True)
            with input_col:
                return st.selectbox(label, options, index=index, key=key, label_visibility='collapsed')

        occasion = compact_select('Occasion', OCCASIONS, 4, 'occasion')
        style = compact_select('Fashion aesthetic', STYLES, 2, 'style')
        garment = compact_select('Garment', GARMENTS, 0, 'garment')
        st.markdown('**Color palette**')
        for row_start in (0, 4):
            swatch_cols = st.columns(4, gap='small')
            for j, col in enumerate(swatch_cols):
                i = row_start + j
                item = SWATCH_PALETTE[i]
                with col:
                    st.button(item['name'], key=f'swatch_{i}', on_click=choose_color,
                              args=(item['name'],), use_container_width=True,
                              help=f"{item['name']} · {item['hex']} · {item['description']}")
        color_name = st.session_state.studio_color
        color = colors[color_name]
        st.markdown(f'<div class="swatch-note">Selected: {html.escape(color_name)} · {color["hex"]}</div>', unsafe_allow_html=True)
        st.markdown('**Luxury accessories**')
        selected = []
        acc_cols = st.columns(2, gap='small')
        for i, name in enumerate(ACCESSORIES):
            with acc_cols[i % 2]:
                if st.checkbox(name, value=name != 'Sunglasses', key=f'accessory_{name}'):
                    selected.append(name)
        prompt = OutfitAIEngine.build_fashion_prompt(occasion,style,garment,color_name,color['hex'],selected)
        look = {'Occasion':occasion,'Aesthetic':style,'Garment':garment,'Color':color_name,'Accessories':', '.join(selected) or 'None'}
        generate = st.button('✦ Generate My Outfit',type='primary',use_container_width=True,disabled=not ready)

# Store the last successful look so changing controls does not mislabel an old image.
def request_regeneration():
    st.session_state.regenerate_requested = True

with runway:
    with st.container(border=True, key="runway"):
        st.markdown('<div class="section-title">Runway Showcase</div><div class="section-sub">Your AI-generated fashion editorial.</div>',unsafe_allow_html=True)
        regenerate = st.session_state.pop('regenerate_requested',False)
        if (generate or regenerate) and ready:
            if time.monotonic()-st.session_state.get('last_request',-1000.) < 10:
                st.warning('Please allow a few seconds between requests.')
            else:
                st.session_state.last_request = time.monotonic()
                try:
                    with st.spinner('The studio is designing your look…'):
                        image = OutfitAIEngine.generate_image(prompt)
                        buffer = io.BytesIO()
                        image.save(buffer,format='PNG')
                    st.session_state.outfit_result = {'png':buffer.getvalue(),'look':look.copy(),'prompt':prompt}
                except (ValueError,RuntimeError) as exc:
                    st.error(str(exc))
                except Exception:
                    st.error('Something went wrong during generation. Please try again later.')
        result = st.session_state.get('outfit_result')
        displayed_look = result['look'] if result else look
        picture, details = st.columns([1.45,1],gap='small')
        with picture:
            if result:
                st.image(result['png'],use_container_width=True)
                st.caption('AI-generated fashion visualization')
            else:
                st.markdown('<div class="runway-empty"><div class="mark">✧</div><strong>Every look begins with an idea.</strong><p>Choose your preferences and generate your fashion editorial.</p></div>',unsafe_allow_html=True)
        with details:
            if result:
                st.markdown('<div class="studio-success">✓ Generated successfully</div>', unsafe_allow_html=True)
            title = 'Your Look' if result else 'Your Styling Plan'
            rows = ''.join(f'<div class="look-line"><b>{html.escape(k)}:</b> {html.escape(v)}</div>' for k,v in displayed_look.items())
            st.markdown(f'<div class="look-card"><h3>{title}</h3>{rows}</div>',unsafe_allow_html=True)
            tags = [displayed_look['Aesthetic'],displayed_look['Occasion'],displayed_look['Garment'],displayed_look['Color']]
            st.markdown('<div class="look-card"><h3>Style Tags</h3>'+''.join(f'<span class="tag">{html.escape(tag)}</span>' for tag in tags)+'</div>',unsafe_allow_html=True)
            if result:
                st.download_button('↓ Download Image',data=result['png'],file_name='outfit_vision.png',mime='image/png',use_container_width=True)
                st.button('↻ Regenerate',on_click=request_regeneration,use_container_width=True,disabled=not ready,help='Generate a new image with your current selections.')
        if result and result['prompt'] != prompt:
            st.info('Showing your previous generated look. Generate again to apply your current selections.')
        with st.expander('AI fashion prompt',expanded=False):
            st.caption('Current styling selections')
            st.code(prompt,language=None,wrap_lines=True)
            if result and result['prompt'] != prompt:
                st.caption('Prompt used for the displayed image')
                st.code(result['prompt'],language=None,wrap_lines=True)

# Project attribution and portfolio footer.
st.html("""<style>
.studio-footer { margin:1.2rem 0 .45rem; padding:1.15rem 1.1rem; text-align:center; border-top:1px solid #dfd0e9; border-radius:14px; background:linear-gradient(135deg,#faf8f5,#f4ebf7,#faf8f5); color:#59436d; }
.studio-footer .footer-mark {font-size:1.55rem;color:#7E57C2;line-height:1.1;}
.studio-footer .footer-name {font:bold 1.55rem Georgia,serif;color:#42225e;margin:.3rem 0;}
.studio-footer .footer-tagline {font-size:.88rem;margin:.25rem 0 .7rem;}
.studio-footer .footer-about {max-width:680px;margin:.65rem auto;font-size:.85rem;line-height:1.6;}
.studio-footer .footer-credit {font-weight:650;color:#542078;margin:.8rem 0 .25rem;}
.studio-footer .footer-school {font-size:.83rem;}
.studio-footer .footer-links {margin:.8rem 0;}
.studio-footer .footer-links a {display:inline-block;border:1px solid #d8c7e8;border-radius:24px;padding:.35rem .9rem;background:#fffafc;text-decoration:none;color:#542078;font-weight:600;font-size:.83rem;}
.studio-footer .footer-links a:hover {background:#ede1f1;}
.studio-footer .footer-links a:focus-visible {outline:2px solid #542078;outline-offset:3px;}
.studio-footer .footer-small {font-size:.74rem;color:#70627e;line-height:1.5;margin:.25rem 0;}
</style>
<footer class="studio-footer" aria-label="About AI Outfit Vision Studio">
<div class="footer-mark" aria-hidden="true">✧</div>
<div class="footer-name">AI Outfit Vision Studio</div>
<div class="footer-tagline">Where artificial intelligence meets fashion.</div>
<div class="footer-about"><strong>About the Project</strong><br>Bridging human intent and machine creativity, AI Outfit Vision Studio is an end-to-end generative AI platform that transforms structured user preferences into photorealistic fashion experiences. Its architecture orchestrates dynamic prompt engineering, RESTful API integration, cloud-based model inference and interactive image rendering through a seamless, human-centered interface.<br><br>Built with Python, Streamlit, Cloudflare Workers AI and FLUX.1 Schnell, the platform explores the intersection of intelligent software engineering and digital commerce, with potential applications in personalized fashion discovery, virtual styling and AI-driven retail experiences.</div>
<div class="footer-credit">Designed &amp; Developed by Heeba Charaniya</div>
<div class="footer-school">Computer Science · University of North Texas</div>
<div class="footer-links"><a href="https://github.com/Hmac1311" target="_blank" rel="noopener noreferrer">GitHub ↗</a></div>
<div class="footer-small">© 2026 Heeba Charaniya. All rights reserved.</div>
<div class="footer-small">Powered by Python, Streamlit &amp; Cloudflare Workers AI · FLUX.1 Schnell</div>
<div class="footer-small">Fashion images are AI-generated visualizations, not photographs of actual products.</div>
</footer>""")
