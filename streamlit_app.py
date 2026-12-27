from pathlib import Path

import cv2
import streamlit as st
from PIL import Image
from streamlit.components.v2 import component

from editor import Editor

st.set_page_config(page_title="Luma · Photo editor", layout="wide")
st.html("""<style>
    [data-testid="stHeader"] {display:none}
    .stMainBlockContainer {padding:0;max-width:none}
    [data-testid="stMainBlockContainer"] > div > div {gap:0}
</style>""")

ui = Path(__file__).resolve().parent / "frontend"
studio = component(
    "luma",
    html=(ui / "editor.html").read_text(encoding="utf-8"),
    css=(ui / "style.css").read_text(encoding="utf-8"),
    js=(ui / "editor.js").read_text(encoding="utf-8"),
)

state = st.session_state
if "photo_editor" not in state:
    state.photo_editor = Editor()
    state.reply = state.photo_editor.view(opened=True)


def process():
    request = state.studio.request
    try:
        reply = state.photo_editor.run(request)
    except (ValueError, RuntimeError) as error:
        reply = {"error": str(error)}
    except (OSError, KeyError, TypeError, OverflowError, Image.DecompressionBombError, cv2.error):
        reply = {"error": "Check your file and settings. Use a still JPEG, PNG or WebP."}
    state.reply = {"id": request["id"], **reply}


studio(key="studio", data=state.reply, on_request_change=process)
