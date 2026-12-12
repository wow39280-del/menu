import json
import math
import os
import random
import time
import dotenv
import streamlit as st
import streamlit.components.v1 as components
from google import genai

# ==========================================
# 1. 인증키(API Key) 설정
# ==========================================
dotenv.load_dotenv()


def get_secret_or_env(key_name: str, default: str = "") -> str:
    try:
        if key_name in st.secrets:
            val = str(st.secrets[key_name]).strip()
            if val:
                return val
    except Exception:
        pass
    return (os.getenv(key_name) or default).strip()


GEMINI_KEY_DEFAULT = (
    get_secret_or_env("geminikey")
    or get_secret_or_env("GEMINI_API_KEY")
    or ""
)

# ==========================================
# 2. 폰트(Font) 설정
# ==========================================
FONT_FAMILY = "'Pretendard', -apple-system, BlinkMacSystemFont, 'Nanum Gothic', sans-serif"
FONT_CSS = f"""
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css" />
<style>
  html, body, [class*="css"], button, input, select, textarea {{
    font-family: {FONT_FAMILY};
  }}
</style>
"""

MAIN_CATEGORIES = ["한식", "양식", "중식", "일식"]

CATEGORY_SVGS = {
    "한식": """<svg viewBox="0 0 64 64" width="44" height="44" style="display:block; margin:0 auto;">
        <circle cx="32" cy="32" r="29" fill="#FEF2F2"/>
        <path d="M15 35 H49 L44 48 H20 Z" fill="#334155" stroke="#1E293B" stroke-width="2.8"/>
        <ellipse cx="32" cy="30" rx="15" ry="6.5" fill="#FFF" stroke="#1E293B" stroke-width="2.5"/>
        <circle cx="35" cy="29" r="4.5" fill="#FACC15" stroke="#1E293B" stroke-width="2"/>
    </svg>""",
    "양식": """<svg viewBox="0 0 64 64" width="44" height="44" style="display:block; margin:0 auto;">
        <circle cx="32" cy="32" r="29" fill="#FEFCE8"/>
        <polygon points="32,13 15,47 49,47" fill="#FACC15" stroke="#1E293B" stroke-width="2.8"/>
        <circle cx="32" cy="32" r="3" fill="#EF4444"/>
        <circle cx="26" cy="40" r="3" fill="#EF4444"/>
        <circle cx="38" cy="40" r="3" fill="#22C55E"/>
    </svg>""",
    "중식": """<svg viewBox="0 0 64 64" width="44" height="44" style="display:block; margin:0 auto;">
        <circle cx="32" cy="32" r="29" fill="#FFFBEB"/>
        <path d="M15 34 H49 C49 44, 41 49, 32 49 C23 49, 15 44, 15 34 Z" fill="#FDE047" stroke="#1E293B" stroke-width="2.8"/>
        <line x1="22" y1="12" x2="35" y2="26" stroke="#1E293B" stroke-width="2.8" stroke-linecap="round"/>
        <line x1="30" y1="11" x2="41" y2="25" stroke="#1E293B" stroke-width="2.8" stroke-linecap="round"/>
    </svg>""",
    "일식": """<svg viewBox="0 0 64 64" width="44" height="44" style="display:block; margin:0 auto;">
        <circle cx="32" cy="32" r="29" fill="#F0F9FF"/>
        <rect x="15" y="28" width="34" height="13" rx="6" fill="#FFF" stroke="#1E293B" stroke-width="2.8"/>
        <path d="M16 31 Q32 21 48 31 Z" fill="#FB7185" stroke="#1E293B" stroke-width="2.2"/>
    </svg>""",
}


def wrap_svg(bg: str, body: str, size: int = 38) -> str:
    return (
        f'<svg viewBox="0 0 64 64" width="{size}" height="{size}" style="flex-shrink:0; display:inline-block;">'
        f'<circle cx="32" cy="32" r="29" fill="{bg}"/>'
        f"{body}"
        f"</svg>"
    )


MENU_INNER_GRAPHICS = {
    "국밥": ('#F8FAFC', '<path d="M16 35 H48 L44 48 H20 Z" fill="#E2E8F0" stroke="#1E293B" stroke-width="2.6"/><ellipse cx="32" cy="31" rx="15" ry="6" fill="#FFF" stroke="#1E293B" stroke-width="2.4"/><circle cx="32" cy="31" r="4" fill="#FB7185"/>'),
    "찌개": ('#FEE2E2', '<path d="M16 35 H48 L44 48 H20 Z" fill="#EF4444" stroke="#1E293B" stroke-width="2.6"/><ellipse cx="32" cy="31" rx="15" ry="6" fill="#FCA5A5" stroke="#1E293B" stroke-width="2.4"/><circle cx="28" cy="31" r="2.5" fill="#FACC15"/><circle cx="36" cy="31" r="2.5" fill="#22C55E"/>'),
    "전골": ('#FFEDD5', '<rect x="15" y="28" width="34" height="17" rx="4" fill="#EA580C" stroke="#1E293B" stroke-width="2.6"/><line x1="12" y1="35" x2="15" y2="35" stroke="#1E293B" stroke-width="3"/><line x1="49" y1="35" x2="52" y2="35" stroke="#1E293B" stroke-width="3"/>'),
    "구이": ('#FFE4E6', '<rect x="17" y="22" width="30" height="20" rx="5" fill="#E11D48" stroke="#1E293B" stroke-width="2.6"/><line x1="23" y1="22" x2="23" y2="42" stroke="#FFF" stroke-width="2" stroke-dasharray="3 3"/><line x1="41" y1="22" x2="41" y2="42" stroke="#FFF" stroke-width="2" stroke-dasharray="3 3"/>'),
    "비빔밥": ('#ECFCCB', '<path d="M15 35 H49 L44 48 H20 Z" fill="#64748B" stroke="#1E293B" stroke-width="2.6"/><ellipse cx="32" cy="31" rx="15" ry="6" fill="#FEF9C3" stroke="#1E293B" stroke-width="2.4"/><circle cx="32" cy="30" r="4.5" fill="#FACC15" stroke="#1E293B" stroke-width="1.8"/>'),
    "볶음": ('#FEF3C7', '<path d="M15 33 H49 C49 44, 41 49, 32 49 C23 49, 15 44, 15 33 Z" fill="#F97316" stroke="#1E293B" stroke-width="2.6"/><path d="M20 29 L44 25" stroke="#1E293B" stroke-width="2.6" stroke-linecap="round"/>'),
    "백반": ('#FEF9C3', '<rect x="14" y="20" width="36" height="24" rx="4" fill="#FFF" stroke="#1E293B" stroke-width="2.6"/><circle cx="25" cy="32" r="7" fill="#F8FAFC" stroke="#1E293B" stroke-width="2"/><circle cx="39" cy="27" r="3.5" fill="#EF4444"/>'),
    "수육·보쌈": ('#FCE7F3', '<rect x="17" y="25" width="14" height="16" rx="4" fill="#F9A8D4" stroke="#1E293B" stroke-width="2.4"/><rect x="33" y="24" width="14" height="16" rx="4" fill="#EC4899" stroke="#1E293B" stroke-width="2.4"/>'),
    "냉면·국수": ('#E0F2FE', '<path d="M16 34 H48 L43 47 H21 Z" fill="#BAE6FD" stroke="#1E293B" stroke-width="2.6"/><path d="M21 30 Q26 22 32 30 T43 30" fill="none" stroke="#0284C7" stroke-width="2.8" stroke-linecap="round"/>'),
    "전·부침": ('#FEF3C7', '<circle cx="32" cy="33" r="15" fill="#FBBF24" stroke="#1E293B" stroke-width="2.6"/><line x1="22" y1="26" x2="27" y2="31" stroke="#22C55E" stroke-width="2.5" stroke-linecap="round"/>'),
    "파스타": ('#FEE2E2', '<path d="M15 34 H49 C49 44, 41 49, 32 49 C23 49, 15 44, 15 34 Z" fill="#EF4444" stroke="#1E293B" stroke-width="2.6"/><path d="M20 30 Q26 20 32 30 T44 30" fill="none" stroke="#FDE047" stroke-width="3" stroke-linecap="round"/>'),
    "피자": ('#FEF08A', '<polygon points="32,13 15,47 49,47" fill="#FACC15" stroke="#1E293B" stroke-width="2.6"/><circle cx="32" cy="32" r="3.2" fill="#EF4444"/><circle cx="38" cy="40" r="3.2" fill="#22C55E"/>'),
    "햄버거": ('#FEF3C7', '<path d="M16 28 C16 17, 48 17, 48 28 Z" fill="#FBBF24" stroke="#1E293B" stroke-width="2.6"/><rect x="14" y="30" width="36" height="4.5" rx="2" fill="#22C55E" stroke="#1E293B" stroke-width="2"/><rect x="15" y="35" width="34" height="5.5" rx="2.5" fill="#7C2D12" stroke="#1E293B" stroke-width="2"/>'),
    "리조또": ('#F3E8FF', '<path d="M15 35 H49 L44 48 H20 Z" fill="#FFF" stroke="#1E293B" stroke-width="2.6"/><ellipse cx="32" cy="31" rx="15" ry="6" fill="#FDE68A" stroke="#1E293B" stroke-width="2.2"/>'),
    "스테이크": ('#FFE4E6', '<ellipse cx="32" cy="33" rx="16" ry="11" transform="rotate(-12 32 33)" fill="#B91C1C" stroke="#1E293B" stroke-width="2.6"/>'),
    "샌드위치": ('#DCFCE7', '<polygon points="15,42 32,20 49,42" fill="#FEF08A" stroke="#1E293B" stroke-width="2.6"/><line x1="19" y1="36" x2="45" y2="36" stroke="#22C55E" stroke-width="3"/>'),
    "샐러드": ('#ECFCCB', '<path d="M15 34 H49 C49 44, 41 49, 32 49 C23 49, 15 44, 15 34 Z" fill="#4ADE80" stroke="#1E293B" stroke-width="2.6"/><circle cx="32" cy="26" r="3" fill="#EF4444"/>'),
    "그라탕": ('#FEF9C3', '<rect x="15" y="27" width="34" height="17" rx="5" fill="#F59E0B" stroke="#1E293B" stroke-width="2.6"/><ellipse cx="32" cy="28" rx="15" ry="5" fill="#FEF08A" stroke="#1E293B" stroke-width="2"/>'),
    "오믈렛": ('#FEF3C7', '<ellipse cx="32" cy="34" rx="17" ry="10" fill="#FACC15" stroke="#1E293B" stroke-width="2.6"/><path d="M21 33 Q32 27 43 33" fill="none" stroke="#EF4444" stroke-width="2.4" stroke-linecap="round"/>'),
    "바베큐": ('#FFEDD5', '<rect x="16" y="26" width="32" height="14" rx="5" fill="#9A3412" stroke="#1E293B" stroke-width="2.6"/>'),
    "짜장면": ('#E2E8F0', '<path d="M15 34 H49 C49 44, 41 49, 32 49 C23 49, 15 44, 15 34 Z" fill="#1E293B" stroke="#0F172A" stroke-width="2.6"/><path d="M20 30 Q26 22 32 30 T44 30" fill="none" stroke="#475569" stroke-width="2.8" stroke-linecap="round"/>'),
    "짬뽕": ('#FEE2E2', '<path d="M15 34 H49 C49 44, 41 49, 32 49 C23 49, 15 44, 15 34 Z" fill="#DC2626" stroke="#1E293B" stroke-width="2.6"/><path d="M20 30 Q26 22 32 30 T44 30" fill="none" stroke="#FDE047" stroke-width="2.6" stroke-linecap="round"/>'),
    "볶음밥": ('#FEF9C3', '<path d="M15 35 H49 L44 48 H20 Z" fill="#FDE047" stroke="#1E293B" stroke-width="2.6"/><circle cx="27" cy="31" r="2.3" fill="#22C55E"/>'),
    "탕수육": ('#FEF3C7', '<rect x="17" y="25" width="13" height="12" rx="3" fill="#F59E0B" stroke="#1E293B" stroke-width="2.3"/><rect x="33" y="24" width="13" height="12" rx="3" fill="#FBBF24" stroke="#1E293B" stroke-width="2.3"/>'),
    "마라탕": ('#FFE4E6', '<path d="M15 34 H49 C49 44, 41 49, 32 49 C23 49, 15 44, 15 34 Z" fill="#B91C1C" stroke="#1E293B" stroke-width="2.6"/><circle cx="33" cy="28" r="3.5" fill="#FACC15"/>'),
    "마라샹궈": ('#FFEDD5', '<rect x="16" y="26" width="32" height="18" rx="4" fill="#EA580C" stroke="#1E293B" stroke-width="2.6"/><circle cx="33" cy="34" r="3" fill="#22C55E"/>'),
    "딤섬": ('#F1F5F9', '<path d="M18 42 C18 28, 46 28, 46 42 Z" fill="#FFFBEB" stroke="#1E293B" stroke-width="2.6"/><path d="M32 29 L32 41" stroke="#CBD5E1" stroke-width="2"/>'),
    "양꼬치": ('#FEE2E2', '<line x1="14" y1="44" x2="48" y2="18" stroke="#92400E" stroke-width="3" stroke-linecap="round"/><rect x="20" y="33" width="8" height="8" rx="2" transform="rotate(-38 24 37)" fill="#EF4444" stroke="#1E293B" stroke-width="2"/>'),
    "깐풍기": ('#FCE7F3', '<circle cx="25" cy="31" r="7" fill="#F97316" stroke="#1E293B" stroke-width="2.4"/><circle cx="39" cy="31" r="7" fill="#EA580C" stroke="#1E293B" stroke-width="2.4"/>'),
    "울면·우동": ('#E0E7FF', '<path d="M15 34 H49 C49 44, 41 49, 32 49 C23 49, 15 44, 15 34 Z" fill="#93C5FD" stroke="#1E293B" stroke-width="2.6"/><path d="M20 30 Q26 22 32 30 T44 30" fill="none" stroke="#FFF" stroke-width="3" stroke-linecap="round"/>'),
    "초밥": ('#FCE7F3', '<rect x="15" y="29" width="34" height="12" rx="5" fill="#FFF" stroke="#1E293B" stroke-width="2.6"/><path d="M16 32 Q32 21 48 32 Z" fill="#FB7185" stroke="#1E293B" stroke-width="2.2"/>'),
    "회": ('#E0F2FE', '<polygon points="15,41 32,20 49,41" fill="#FDA4AF" stroke="#1E293B" stroke-width="2.6"/><line x1="22" y1="34" x2="42" y2="34" stroke="#FFF" stroke-width="2.2"/>'),
    "덮밥": ('#FFEDD5', '<path d="M15 35 H49 L44 48 H20 Z" fill="#1E293B" stroke="#0F172A" stroke-width="2.6"/><ellipse cx="32" cy="31" rx="15" ry="6" fill="#FDE68A" stroke="#1E293B" stroke-width="2.2"/>'),
    "돈카츠": ('#FEF3C7', '<rect x="16" y="24" width="32" height="17" rx="5" fill="#D97706" stroke="#1E293B" stroke-width="2.6"/><line x1="26" y1="24" x2="26" y2="41" stroke="#FEF3C7" stroke-width="2"/>'),
    "라멘": ('#F1F5F9', '<path d="M15 34 H49 C49 44, 41 49, 32 49 C23 49, 15 44, 15 34 Z" fill="#FDE68A" stroke="#1E293B" stroke-width="2.6"/><circle cx="38" cy="29" r="3.5" fill="#92400E"/>'),
    "우동": ('#E0F2FE', '<path d="M15 34 H49 C49 44, 41 49, 32 49 C23 49, 15 44, 15 34 Z" fill="#BAE6FD" stroke="#1E293B" stroke-width="2.6"/><path d="M20 30 Q26 22 32 30 T44 30" fill="none" stroke="#FFF" stroke-width="3.2" stroke-linecap="round"/>'),
    "소바": ('#ECFCCB', '<path d="M15 34 H49 C49 44, 41 49, 32 49 C23 49, 15 44, 15 34 Z" fill="#D9F99D" stroke="#1E293B" stroke-width="2.6"/><path d="M20 30 Q26 22 32 30 T44 30" fill="none" stroke="#78350F" stroke-width="2.6" stroke-linecap="round"/>'),
    "규카츠": ('#FFE4E6', '<rect x="16" y="25" width="32" height="16" rx="4" fill="#DC2626" stroke="#1E293B" stroke-width="2.6"/><rect x="19" y="28" width="26" height="10" rx="2" fill="none" stroke="#FDE68A" stroke-width="2"/>'),
    "텐동": ('#FEF9C3', '<path d="M15 35 H49 L44 48 H20 Z" fill="#334155" stroke="#1E293B" stroke-width="2.6"/><path d="M20 29 L38 18 L35 31 Z" fill="#FBBF24" stroke="#1E293B" stroke-width="2.2"/>'),
    "가라아게": ('#FFEDD5', '<circle cx="24" cy="31" r="6.5" fill="#F59E0B" stroke="#1E293B" stroke-width="2.3"/><circle cx="39" cy="30" r="6.5" fill="#D97706" stroke="#1E293B" stroke-width="2.3"/>'),
}

DEFAULT_CUSTOM_GRAPHIC = (
    '#EEF2FF',
    '<circle cx="32" cy="32" r="14" fill="#6366F1" stroke="#1E293B" stroke-width="2.4"/><circle cx="32" cy="32" r="5" fill="#FACC15"/>',
)

MENU_TYPE_SVGS = {
    name: wrap_svg(bg, body, 38)
    for name, (bg, body) in MENU_INNER_GRAPHICS.items()
}

SUBMENU_CATALOG = {
    cat: [
        {"menu": menu_name, "svg": MENU_TYPE_SVGS[menu_name]}
        for menu_name in items
    ]
    for cat, items in {
        "한식": ["국밥", "찌개", "전골", "구이", "비빔밥", "볶음", "백반", "수육·보쌈", "냉면·국수", "전·부침"],
        "양식": ["파스타", "피자", "햄버거", "리조또", "스테이크", "샌드위치", "샐러드", "그라탕", "오믈렛", "바베큐"],
        "중식": ["짜장면", "짬뽕", "볶음밥", "탕수육", "마라탕", "마라샹궈", "딤섬", "양꼬치", "깐풍기", "울면·우동"],
        "일식": ["초밥", "회", "덮밥", "돈카츠", "라멘", "우동", "소바", "규카츠", "텐동", "가라아게"],
    }.items()
}


def get_menu_svg(menu_name: str, size: int = 38) -> str:
    if menu_name in MENU_INNER_GRAPHICS:
        bg, body = MENU_INNER_GRAPHICS[menu_name]
        return wrap_svg(bg, body, size)
    bg, body = DEFAULT_CUSTOM_GRAPHIC
    return wrap_svg(bg, body, size)


def build_wheel_svg(items, highlight_idx=None):
    cx, cy, r = 190, 190, 184
    if not items:
        return f"""
        <svg width="380" height="380" viewBox="0 0 380 380">
            <circle cx="{cx}" cy="{cy}" r="{r}" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="3" stroke-dasharray="8 6"/>
            <text x="{cx}" y="122" fill="#64748B" font-size="14" font-weight="bold" text-anchor="middle">룰렛이 비어 있습니다</text>
            <text x="{cx}" y="276" fill="#94A3B8" font-size="12" text-anchor="middle">음식 종류를 담고 중앙 '돌리기' 클릭</text>
        </svg>
        """

    palette = ["#FF7438", "#A855F7", "#48D1CC", "#67B968"]
    n = len(items)
    slice_angle = 360.0 / n
    parts = []

    for i, item in enumerate(items):
        start_deg = i * slice_angle - 90.0
        end_deg = (i + 1) * slice_angle - 90.0
        start_rad = math.radians(start_deg)
        end_rad = math.radians(end_deg)

        x1 = cx + r * math.cos(start_rad)
        y1 = cy + r * math.sin(start_rad)
        x2 = cx + r * math.cos(end_rad)
        y2 = cy + r * math.sin(end_rad)
        large_arc = 1 if slice_angle > 180 else 0
        color = palette[i % len(palette)]

        is_win = (highlight_idx is not None and i == highlight_idx)
        stroke_col = "#FACC15" if is_win else "rgba(255,255,255,0.35)"
        stroke_w = "4" if is_win else "1.5"

        d = f"M {cx} {cy} L {x1:.2f} {y1:.2f} A {r} {r} 0 {large_arc} 1 {x2:.2f} {y2:.2f} Z"
        parts.append(f'<path d="{d}" fill="{color}" stroke="{stroke_col}" stroke-width="{stroke_w}"/>')

        mid_deg = (start_deg + end_deg) / 2.0
        mid_rad = math.radians(mid_deg)
        icon_dist = 114.0
        ix = cx + icon_dist * math.cos(mid_rad)
        iy = cy + icon_dist * math.sin(mid_rad)
        rot_upright = mid_deg + 90.0

        bg_c, inner_body = MENU_INNER_GRAPHICS.get(item["name"], DEFAULT_CUSTOM_GRAPHIC)
        label = item["name"]
        if len(label) > 6:
            label = label[:5] + "…"

        parts.append(
            f'<g transform="translate({ix:.2f}, {iy:.2f}) rotate({rot_upright:.2f})">'
            f'  <g transform="translate(-18, -28) scale(0.56)">'
            f'    <circle cx="32" cy="32" r="29" fill="{bg_c}" stroke="rgba(15,23,42,0.18)" stroke-width="2"/>'
            f'    {inner_body}'
            f'  </g>'
            f'  <text x="0" y="19" fill="#FFFFFF" font-size="11.5" font-weight="800" '
            f'        text-anchor="middle" dominant-baseline="middle" '
            f'        style="text-shadow: 0 1px 3px rgba(15,23,42,0.75);">{label}</text>'
            f'</g>'
        )

    return f'<svg width="380" height="380" viewBox="0 0 380 380">{"".join(parts)}</svg>'


def render_center_roulette(items, highlight_idx=None, spin_id=0, final_angle=0.0, animate=False, scroll_to=False, key_suffix="0"):
    disabled = len(items) == 0
    svg_html = build_wheel_svg(items, highlight_idx=highlight_idx)
    anim_css = ""
    if animate and not disabled:
        anim_name = f"spinWheel_{spin_id}_{key_suffix}"
        anim_css = f"""
        <style>
          @keyframes {anim_name} {{
            0% {{ transform: rotate(0deg); }}
            100% {{ transform: rotate({final_angle:.2f}deg); }}
          }}
          #wheel-rotator {{
            animation: {anim_name} 3.2s cubic-bezier(0.15, 0.85, 0.25, 1) forwards;
          }}
        </style>
        """
    elif not disabled and final_angle != 0.0:
        anim_css = f"""
        <style>
          #wheel-rotator {{
            transform: rotate({final_angle:.2f}deg);
          }}
        </style>
        """

    scroll_js = ""
    if scroll_to:
        scroll_js = """
        <script>
          try {
            const el = window.parent.document.getElementById("roulette-section");
            if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
          } catch (e) {}
        </script>
        """

    html_code = f"""
    <!DOCTYPE html>
    <html lang="ko">
    <head>
    <meta charset="UTF-8" />
    <style>
      * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: {FONT_FAMILY}; }}
      body {{
        background: transparent;
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 16px 0 6px 0;
        user-select: none;
      }}
      .wheel-stage {{
        position: relative;
        width: 410px;
        height: 415px;
        display: flex;
        align-items: center;
        justify-content: center;
      }}
      .wheel-frame {{
        position: relative;
        width: 380px;
        height: 380px;
        border-radius: 50%;
        box-shadow: 0 18px 42px rgba(15, 23, 42, 0.28);
        background: #ffffff;
        margin-top: 16px;
      }}
      #wheel-rotator {{
        width: 380px;
        height: 380px;
        transform-origin: 190px 190px;
      }}
      .center-spin-btn {{
        position: absolute;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        width: 94px;
        height: 94px;
        border-radius: 50%;
        border: 4px solid #1D4ED8;
        background: radial-gradient(circle at 32% 28%, #60A5FA 0%, #2563EB 65%, #1D4ED8 100%);
        color: #FFFFFF;
        font-size: 15px;
        font-weight: 800;
        cursor: pointer;
        box-shadow: 0 8px 20px rgba(37, 99, 235, 0.45), inset 0 2px 6px rgba(255, 255, 255, 0.45);
        transition: transform 0.14s ease, filter 0.14s ease;
        z-index: 20;
        display: flex;
        align-items: center;
        justify-content: center;
      }}
      .center-spin-btn:hover:not(:disabled) {{
        transform: translate(-50%, -50%) scale(1.05);
        filter: brightness(1.06);
      }}
      .center-spin-btn:active:not(:disabled) {{
        transform: translate(-50%, -50%) scale(0.96);
      }}
      .center-spin-btn:disabled {{
        background: #94A3B8;
        border-color: #64748B;
        cursor: not-allowed;
        opacity: 0.85;
      }}
      .top-pointer {{
        position: absolute;
        top: 2px;
        left: 50%;
        transform: translateX(-50%);
        width: 0;
        height: 0;
        border-left: 16px solid transparent;
        border-right: 16px solid transparent;
        border-top: 30px solid #FACC15;
        filter: drop-shadow(0 0 3px #FFFFFF) drop-shadow(0 3px 6px rgba(0, 0, 0, 0.65));
        z-index: 25;
      }}
    </style>
    {anim_css}
    </head>
    <body>
      <div class="wheel-stage">
        <div class="top-pointer" title="선택 위치"></div>
        <div class="wheel-frame">
          <div id="wheel-rotator">{svg_html}</div>
          <button id="center-spin-trigger" class="center-spin-btn" type="button" {"disabled" if disabled else ""}>돌리기</button>
        </div>
      </div>
      <script>
        const btn = document.getElementById("center-spin-trigger");
        if (btn && !btn.disabled) {{
          btn.addEventListener("click", () => {{
            try {{
              const buttons = Array.from(window.parent.document.querySelectorAll("button"));
              const target = buttons.find((b) => b.innerText && b.innerText.trim() === "중앙룰렛트리거");
              if (target) target.click();
            }} catch (e) {{}}
          }});
        }}
      </script>
      {scroll_js}
    </body>
    </html>
    """
    components.html(html_code, height=440)


def render_address_picker_map(default_address: str = "부산 부산진구 서전로 10"):
    map_html = f"""
    <!DOCTYPE html>
    <html lang="ko">
    <head>
      <meta charset="UTF-8" />
      <link
        rel="stylesheet"
        href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
      />
      <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
      <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: {FONT_FAMILY}; }}
        body {{ background: transparent; }}
        .picker-wrap {{
          border: 1px solid #CBD5E1;
          border-radius: 12px;
          padding: 10px;
          background: #F8FAFC;
        }}
        #addr-map {{
          width: 100%;
          height: 240px;
          border-radius: 10px;
          border: 1px solid #E2E8F0;
          z-index: 1;
        }}
        .addr-bar {{
          margin-top: 8px;
          display: flex;
          gap: 8px;
          align-items: center;
          justify-content: space-between;
          flex-wrap: wrap;
        }}
        .addr-preview {{
          font-size: 12.5px;
          color: #0F172A;
          background: #FFFFFF;
          border: 1px solid #E2E8F0;
          border-radius: 8px;
          padding: 6px 10px;
          flex: 1;
          min-width: 180px;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }}
        .apply-btn {{
          background: #2563EB;
          color: #FFFFFF;
          border: none;
          border-radius: 8px;
          padding: 7px 12px;
          font-size: 12.5px;
          font-weight: 700;
          cursor: pointer;
        }}
        .apply-btn:hover {{
          background: #1D4ED8;
        }}
      </style>
    </head>
    <body>
      <div class="picker-wrap">
        <div id="addr-map"></div>
        <div class="addr-bar">
          <div id="picked-addr-text" class="addr-preview">
            지도를 클릭해 위치를 선택하세요 (현재: {default_address})
          </div>
          <button id="send-addr-btn" class="apply-btn" type="button">
            이 주소로 적용
          </button>
        </div>
      </div>

      <script>
        const initialLat = 35.1578;
        const initialLng = 129.0592;
        let selectedAddress = {json.dumps(default_address, ensure_ascii=False)};

        const map = L.map("addr-map").setView([initialLat, initialLng], 14);
        L.tileLayer("https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png", {{
          maxZoom: 19,
          attribution: "&copy; OpenStreetMap"
        }}).addTo(map);

        let marker = L.marker([initialLat, initialLng], {{ draggable: true }}).addTo(map);

        async function reverseGeocode(lat, lng) {{
          const textEl = document.getElementById("picked-addr-text");
          textEl.innerText = "주소를 불러오는 중...";
          try {{
            const url = `https://nominatim.openstreetmap.org/reverse?format=jsonv2&lat=${{lat}}&lon=${{lng}}&accept-language=ko`;
            const res = await fetch(url, {{
              headers: {{ "Accept": "application/json" }}
            }});
            const data = await res.json();
            const addr = data.display_name || `${{lat.toFixed(5)}}, ${{lng.toFixed(5)}}`;
            selectedAddress = addr;
            textEl.innerText = addr;
          }} catch (err) {{
            selectedAddress = `위도 ${{lat.toFixed(5)}}, 경도 ${{lng.toFixed(5)}}`;
            textEl.innerText = selectedAddress;
          }}
        }}

        map.on("click", (e) => {{
          marker.setLatLng(e.latlng);
          reverseGeocode(e.latlng.lat, e.latlng.lng);
        }});

        marker.on("dragend", () => {{
          const pos = marker.getLatLng();
          reverseGeocode(pos.lat, pos.lng);
        }});

        document.getElementById("send-addr-btn").addEventListener("click", () => {{
          try {{
            const doc = window.parent.document;
            const inputs = Array.from(doc.querySelectorAll('input[type="text"]'));
            const targetInput = inputs.find((el) =>
              el.placeholder && el.placeholder.includes("부산 부산진구 서전로 10")
            );
            if (targetInput) {{
              const nativeSetter = Object.getOwnPropertyDescriptor(
                window.parent.HTMLInputElement.prototype,
                "value"
              ).set;
              nativeSetter.call(targetInput, selectedAddress);
              targetInput.dispatchEvent(new Event("input", {{ bubbles: true }}));
              targetInput.dispatchEvent(new Event("change", {{ bubbles: true }}));
            }}
            const buttons = Array.from(doc.querySelectorAll("button"));
            const applyBtn = buttons.find((b) => b.innerText && b.innerText.trim() === "주소 적용");
            if (applyBtn) applyBtn.click();
          }} catch (e) {{}}
        }});
      </script>
    </body>
    </html>
    """
    components.html(map_html, height=305)


@st.cache_data(ttl=300, show_spinner=False)
def ask_gemini_for_restaurants(address_text: str, category_name: str, type_name: str, headcount: int, api_key: str):
    """입력한 주소와 당첨된 음식 종류를 바탕으로 해당 음식의 '전문점'만 추천합니다."""
    client = genai.Client(api_key=api_key)
    prompt = f"""
사용자가 입력한 위치/주소: "{address_text}"
식사 인원: {headcount}명
룰렛으로 정해진 음식 종류: [{category_name}] {type_name}

위 위치 주변에서 '{type_name}'(분류: {category_name})을(를) 주력 메뉴로 판매하는 **전문점**만 최대 3곳 추천해줘.

[엄격한 규칙]
1. 반드시 '{type_name}' 전문점만 추천해. 해당 음식 전문점이 아닌 다른 종류의 유명 맛집(예: 국밥 찾는데 돈카츠집 추천, 파스타 찾는데 고깃집 추천 등)은 절대 포함하지 마.
2. 억지로 끼워 맞추면서 "전문점은 아니지만~" 같은 변명성 추천이나 수정 대안을 적지 마.
3. 만약 입력한 위치 바로 근처에 해당 음식 전문점이 3곳 미만이면, 반경을 조금 넓혀서라도 실제 '{type_name}' 전문점으로만 채워줘.
4. 각 식당마다 [가게명 / 예상 위치·거리감 / 추천 이유] 형태로 깔끔하게 정리해줘.
5. 세부 메뉴는 매장이나 배달 앱에서 취향대로 고르도록 짧게 안내하고, 실시간 영업 여부나 정확한 거리(m)는 지도 앱에서 한 번 더 확인하라고 마지막에 한 줄만 적어줘.
""".strip()
    resp = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
    return resp.text


st.set_page_config(page_title="오늘 뭐 먹지? 음식 룰렛", layout="wide")
st.markdown(FONT_CSS, unsafe_allow_html=True)
st.markdown("<h1 style='text-align: center;'>오늘 뭐 먹지? 음식 종류 룰렛</h1>", unsafe_allow_html=True)
st.markdown(
    "<p style='text-align: center; color: gray;'>먹고 싶은 음식 종류를 담고 룰렛 중앙의 <b>돌리기</b> 버튼을 눌러보세요! 위쪽 노란 화살표(▼)가 가리키는 칸이 선택됩니다.</p>",
    unsafe_allow_html=True,
)
st.divider()

if "active_category" not in st.session_state:
    st.session_state.active_category = "한식"
if "selected_submenus" not in st.session_state:
    st.session_state.selected_submenus = {cat: [] for cat in MAIN_CATEGORIES}
if "custom_menus" not in st.session_state:
    st.session_state.custom_menus = []
if "selected_custom_menus" not in st.session_state:
    st.session_state.selected_custom_menus = []
if "spin_count" not in st.session_state:
    st.session_state.spin_count = 0
if "last_result" not in st.session_state:
    st.session_state.last_result = None
if "user_address" not in st.session_state:
    st.session_state.user_address = "부산 부산진구 서전로 10"

st.markdown(
    """
    <style>
    .cat-box-active {
        border: 2px solid #E11D48;
        background-color: #FFF1F2;
        border-radius: 12px;
        padding: 10px 6px 6px 6px;
        text-align: center;
    }
    .cat-box-idle {
        border: 1px solid #E2E8F0;
        background-color: #FFFFFF;
        border-radius: 12px;
        padding: 10px 6px 6px 6px;
        text-align: center;
    }
    .menu-tile {
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 8px 10px;
        background-color: #FFFFFF;
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 6px;
    }
    .menu-tile-checked {
        border: 1.5px solid #E11D48;
        border-radius: 10px;
        padding: 8px 10px;
        background-color: #FFF1F2;
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 6px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

left_col, right_col = st.columns([1.15, 1.1], gap="large")

with left_col:
    st.subheader("1. 주소 입력 · 인원 · 음식 종류 선택")

    with st.form(key="user_address_form", clear_on_submit=False):
        addr_c1, addr_c2 = st.columns([3.2, 1.0])
        with addr_c1:
            addr_input = st.text_input(
                "기준 주소 또는 동네/역 입력",
                value=st.session_state.user_address,
                placeholder="예: 부산 부산진구 서전로 10, 부산대, 강남역...",
                label_visibility="collapsed",
            )
        with addr_c2:
            addr_saved = st.form_submit_button("주소 적용", use_container_width=True)

    show_map = st.checkbox("🗺️ 지도로 위치 찍어서 주소 찾기", value=True)
    if show_map:
        render_address_picker_map(st.session_state.user_address)

    if addr_saved:
        if addr_input.strip():
            st.session_state.user_address = addr_input.strip()
            st.session_state.last_result = None
            st.success(f"적용된 주소: {st.session_state.user_address}")
        else:
            st.warning("주소를 입력해 주세요.")

    cur_address = st.session_state.user_address
    st.caption(f"📍 현재 입력된 주소: **{cur_address}**")

    headcount = st.number_input("식사 인원수 (명)", min_value=1, max_value=20, value=2, step=1)

    st.markdown("**원하는 음식 직접 추가**")
    with st.form(key="custom_menu_form", clear_on_submit=True):
        c_cat_col, c_name_col, c_btn_col = st.columns([1.1, 2.1, 1.0])
        with c_cat_col:
            custom_cat = st.selectbox("분류", MAIN_CATEGORIES, label_visibility="collapsed")
        with c_name_col:
            custom_name = st.text_input(
                "음식 이름 직접 입력",
                placeholder="예: 쌀국수, 타코, 닭갈비, 마라탕면...",
                label_visibility="collapsed",
            )
        with c_btn_col:
            custom_add = st.form_submit_button("+ 룰렛에 추가", use_container_width=True)

    if custom_add:
        cleaned_name = custom_name.strip()
        if not cleaned_name:
            st.warning("추가할 음식 이름을 입력해 주세요.")
        else:
            existing_names = {m["menu"] for cat in MAIN_CATEGORIES for m in SUBMENU_CATALOG[cat]} | {
                m["menu"] for m in st.session_state.custom_menus
            }
            if cleaned_name in existing_names:
                for m in st.session_state.custom_menus:
                    if m["menu"] == cleaned_name:
                        key_id = f"{m['category']}::{m['menu']}"
                        if key_id not in st.session_state.selected_custom_menus:
                            st.session_state.selected_custom_menus.append(key_id)
                        st.session_state[f"cust_chk_{key_id}"] = True
                for cat in MAIN_CATEGORIES:
                    for item in SUBMENU_CATALOG[cat]:
                        if item["menu"] == cleaned_name:
                            if cleaned_name not in st.session_state.selected_submenus[cat]:
                                st.session_state.selected_submenus[cat].append(cleaned_name)
                            st.session_state[f"sub_{cat}_{cleaned_name}"] = True
                st.session_state.last_result = None
                st.rerun()
            else:
                new_item = {
                    "category": custom_cat,
                    "menu": cleaned_name,
                    "svg": get_menu_svg(cleaned_name, 38),
                }
                st.session_state.custom_menus.append(new_item)
                key_id = f"{custom_cat}::{cleaned_name}"
                st.session_state.selected_custom_menus.append(key_id)
                st.session_state[f"cust_chk_{key_id}"] = True
                st.session_state.last_result = None
                st.rerun()

    if st.session_state.custom_menus:
        st.caption("직접 추가한 음식 목록 (체크 시 룰렛에 포함)")
        updated_custom_selected = []
        for idx, c_item in enumerate(st.session_state.custom_menus):
            key_id = f"{c_item['category']}::{c_item['menu']}"
            chk_key = f"cust_chk_{key_id}"
            if chk_key not in st.session_state:
                st.session_state[chk_key] = key_id in st.session_state.selected_custom_menus

            r_c1, r_c2 = st.columns([4.0, 1.0])
            with r_c1:
                is_checked = st.checkbox(
                    f"[{c_item['category']}] {c_item['menu']} (직접 추가)",
                    key=chk_key,
                )
                if is_checked:
                    updated_custom_selected.append(key_id)
            with r_c2:
                if st.button("삭제", key=f"cust_del_{idx}_{key_id}", use_container_width=True):
                    st.session_state.custom_menus.pop(idx)
                    st.session_state.selected_custom_menus = [
                        k for k in st.session_state.selected_custom_menus if k != key_id
                    ]
                    st.session_state.pop(chk_key, None)
                    st.session_state.last_result = None
                    st.rerun()
        st.session_state.selected_custom_menus = updated_custom_selected

    all_40_items = [
        {"category": cat, **item}
        for cat in MAIN_CATEGORIES
        for item in SUBMENU_CATALOG[cat]
    ]
    all_searchable_items = all_40_items + [
        {"category": c["category"], "menu": c["menu"], "svg": c["svg"], "is_custom": True}
        for c in st.session_state.custom_menus
    ]

    st.markdown("**빠른 룰렛 채우기**")
    q_col1, q_col2 = st.columns(2)
    with q_col1:
        if st.button("🎲 랜덤으로 8개 채우기", use_container_width=True):
            sample_pool = all_searchable_items if len(all_searchable_items) >= 8 else all_40_items
            picked = random.sample(sample_pool, 8)
            new_sel = {cat: [] for cat in MAIN_CATEGORIES}
            new_custom_sel = []
            for p in picked:
                if p.get("is_custom"):
                    new_custom_sel.append(f"{p['category']}::{p['menu']}")
                else:
                    new_sel[p["category"]].append(p["menu"])
            st.session_state.selected_submenus = new_sel
            st.session_state.selected_custom_menus = new_custom_sel
            for cat in MAIN_CATEGORIES:
                for item in SUBMENU_CATALOG[cat]:
                    st.session_state[f"sub_{cat}_{item['menu']}"] = item["menu"] in new_sel[cat]
            for c in st.session_state.custom_menus:
                kid = f"{c['category']}::{c['menu']}"
                st.session_state[f"cust_chk_{kid}"] = kid in new_custom_sel
            st.session_state.last_result = None
            st.rerun()
    with q_col2:
        if st.button("🗑️ 룰렛 비우기", use_container_width=True):
            st.session_state.selected_submenus = {cat: [] for cat in MAIN_CATEGORIES}
            st.session_state.selected_custom_menus = []
            for cat in MAIN_CATEGORIES:
                for item in SUBMENU_CATALOG[cat]:
                    st.session_state[f"sub_{cat}_{item['menu']}"] = False
            for c in st.session_state.custom_menus:
                kid = f"{c['category']}::{c['menu']}"
                st.session_state[f"cust_chk_{kid}"] = False
            st.session_state.last_result = None
            st.rerun()

    st.markdown("**음식 종류 검색**")
    search_query = st.text_input(
        "음식 종류 검색",
        placeholder="예: 국밥, 파스타, 피자, 햄버거, 회, 덮밥...",
        key="menu_search_input",
    ).strip()

    if search_query:
        matched_search = [
            m
            for m in all_searchable_items
            if (search_query.lower() in m["menu"].lower()) or (search_query.lower() in m["category"].lower())
        ]
        if matched_search:
            st.caption(f"검색 결과 {len(matched_search)}종")
            s_cols = st.columns(2)
            for idx, m in enumerate(matched_search[:8]):
                if m.get("is_custom"):
                    kid = f"{m['category']}::{m['menu']}"
                    in_wheel = kid in st.session_state.selected_custom_menus
                else:
                    in_wheel = m["menu"] in st.session_state.selected_submenus.get(m["category"], [])
                with s_cols[idx % 2]:
                    st.markdown(
                        f"<div style='display:flex; align-items:center; gap:6px; margin-bottom:4px;'>"
                        f"{m['svg']}"
                        f"<span style='font-size:13px; font-weight:600;'>[{m['category']}] {m['menu']}</span>"
                        f"</div>",
                        unsafe_allow_html=True,
                    )
                    btn_txt = "✓ 담김" if in_wheel else "+ 담기"
                    if st.button(btn_txt, key=f"srch_{m['category']}_{m['menu']}", use_container_width=True):
                        if m.get("is_custom"):
                            kid = f"{m['category']}::{m['menu']}"
                            if kid in st.session_state.selected_custom_menus:
                                st.session_state.selected_custom_menus.remove(kid)
                                st.session_state[f"cust_chk_{kid}"] = False
                            else:
                                st.session_state.selected_custom_menus.append(kid)
                                st.session_state[f"cust_chk_{kid}"] = True
                        else:
                            cat_list = st.session_state.selected_submenus[m["category"]]
                            if m["menu"] in cat_list:
                                cat_list.remove(m["menu"])
                                st.session_state[f"sub_{m['category']}_{m['menu']}"] = False
                            else:
                                cat_list.append(m["menu"])
                                st.session_state[f"sub_{m['category']}_{m['menu']}"] = True
                        st.session_state.last_result = None
                        st.rerun()
        else:
            st.caption("검색어와 일치하는 음식 종류가 없습니다. 위의 '원하는 음식 직접 추가'로 바로 넣어보세요.")

    st.markdown("**카테고리 선택 (카테고리당 10종)**")
    cat_cols = st.columns(4)
    for idx, cat in enumerate(MAIN_CATEGORIES):
        with cat_cols[idx]:
            is_open = st.session_state.active_category == cat
            box_cls = "cat-box-active" if is_open else "cat-box-idle"
            st.markdown(
                f'<div class="{box_cls}">{CATEGORY_SVGS[cat]}</div>',
                unsafe_allow_html=True,
            )
            btn_label = f"▼ {cat}" if is_open else f"▶ {cat}"
            if st.button(btn_label, key=f"main_cat_{cat}", use_container_width=True):
                st.session_state.active_category = cat
                st.rerun()

    cur_cat = st.session_state.active_category
    displayed_submenus = SUBMENU_CATALOG[cur_cat]

    st.markdown(f"### 📂 {cur_cat} 하위 종류 ({len(displayed_submenus)}종)")

    sel_all_col, clear_all_col = st.columns(2)
    with sel_all_col:
        if st.button(f"{cur_cat} 10종 전체 담기", key=f"all_{cur_cat}", use_container_width=True):
            st.session_state.selected_submenus[cur_cat] = [m["menu"] for m in displayed_submenus]
            for m in displayed_submenus:
                st.session_state[f"sub_{cur_cat}_{m['menu']}"] = True
            st.session_state.last_result = None
            st.rerun()
    with clear_all_col:
        if st.button(f"{cur_cat} 선택 비우기", key=f"clear_{cur_cat}", use_container_width=True):
            st.session_state.selected_submenus[cur_cat] = []
            for m in displayed_submenus:
                st.session_state[f"sub_{cur_cat}_{m['menu']}"] = False
            st.session_state.last_result = None
            st.rerun()

    current_chosen_names = set(st.session_state.selected_submenus.get(cur_cat, []))
    updated_names = []
    sub_cols = st.columns(2)
    for idx, item in enumerate(displayed_submenus):
        widget_key = f"sub_{cur_cat}_{item['menu']}"
        if widget_key not in st.session_state:
            st.session_state[widget_key] = item["menu"] in current_chosen_names
        is_chk = st.session_state[widget_key]
        tile_cls = "menu-tile-checked" if is_chk else "menu-tile"
        with sub_cols[idx % 2]:
            st.markdown(
                f"""
                <div class="{tile_cls}">
                    {item['svg']}
                    <div style="font-size:13.5px; font-weight:700; color:#0F172A;">{item['menu']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            checked = st.checkbox(f"{item['menu']} 담기", key=widget_key)
            if checked:
                updated_names.append(item["menu"])
    st.session_state.selected_submenus[cur_cat] = updated_names

    candidates = []
    for cat in MAIN_CATEGORIES:
        chosen_set = set(st.session_state.selected_submenus.get(cat, []))
        for item in SUBMENU_CATALOG[cat]:
            if item["menu"] in chosen_set:
                candidates.append(
                    {
                        "name": item["menu"],
                        "category": cat,
                        "svg": item["svg"],
                    }
                )

    selected_custom_set = set(st.session_state.selected_custom_menus)
    for c_item in st.session_state.custom_menus:
        kid = f"{c_item['category']}::{c_item['menu']}"
        if kid in selected_custom_set:
            candidates.append(
                {
                    "name": c_item["menu"],
                    "category": c_item["category"],
                    "svg": c_item["svg"],
                }
            )

    if st.session_state.last_result:
        prev_names = [c["name"] for c in st.session_state.last_result["candidates"]]
        curr_names = [c["name"] for c in candidates]
        if prev_names != curr_names:
            st.session_state.last_result = None

    gemini_key = st.text_input(
        "Gemini API 키",
        value=GEMINI_KEY_DEFAULT,
        type="password",
        placeholder="AIza... 또는 AQ...",
    )

    if not candidates:
        st.warning("룰렛이 비어 있습니다. 음식 종류를 체크하거나 직접 추가·검색·랜덤 채우기로 담아주세요.")
    else:
        st.info(f"현재 룰렛에 **{len(candidates)}종**이 담겨 있습니다: " + ", ".join([c["name"] for c in candidates]))

with right_col:
    st.markdown('<div id="roulette-section"></div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div style="text-align:center; margin-bottom:4px;">
            <span style="display:inline-block; background:#EA580C; color:#FFF; font-size:12px; font-weight:700; padding:4px 14px; border-radius:999px;">
                오늘의 식사 결정
            </span>
            <h2 style="margin:6px 0 2px 0; font-size:30px; font-weight:900;">음식 룰렛</h2>
            <p style="margin:0; font-size:14px; color:gray;">룰렛 중앙의 <b>돌리기</b> 버튼을 누르면 위쪽 노란 화살표(▼) 위치가 선택됩니다</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    preview_items = st.session_state.last_result["candidates"] if st.session_state.last_result else candidates
    init_final_angle = st.session_state.last_result["final_angle"] if st.session_state.last_result else 0.0
    init_spin_id = st.session_state.last_result["spin_id"] if st.session_state.last_result else 0
    just_spun = bool(st.session_state.pop("_just_spun", False))
    win_idx_to_show = (
        st.session_state.last_result["chosen_idx"]
        if (st.session_state.last_result and not just_spun)
        else None
    )

    render_center_roulette(
        items=preview_items,
        highlight_idx=win_idx_to_show,
        spin_id=init_spin_id,
        final_angle=init_final_angle,
        animate=just_spun,
        scroll_to=just_spun,
        key_suffix="main",
    )

    center_trigger = st.button(
        "중앙룰렛트리거",
        disabled=(len(candidates) == 0),
        key="center_wheel_hidden_trigger",
    )

    components.html(
        """
        <script>
          (function() {
            const hideTrigger = () => {
              try {
                const btns = Array.from(window.parent.document.querySelectorAll("button"));
                for (const b of btns) {
                  if (b.innerText && b.innerText.trim() === "중앙룰렛트리거") {
                    const box = b.closest('[data-testid="stElementContainer"]') || b.parentElement;
                    if (box) {
                      box.style.setProperty("display", "none", "important");
                      box.style.setProperty("height", "0px", "important");
                      box.style.setProperty("margin", "0px", "important");
                      box.style.setProperty("padding", "0px", "important");
                    }
                  }
                }
              } catch (e) {}
            };
            hideTrigger();
            setTimeout(hideTrigger, 150);
            setTimeout(hideTrigger, 600);
          })();
        </script>
        """,
        height=0,
    )

    if center_trigger and candidates:
        chosen_idx = random.randrange(len(candidates))
        slice_angle = 360.0 / len(candidates)
        center_angle_from_top = chosen_idx * slice_angle + slice_angle / 2.0
        final_angle = 360.0 * 6 - center_angle_from_top

        st.session_state.spin_count += 1
        st.session_state.last_result = {
            "chosen": candidates[chosen_idx],
            "chosen_idx": chosen_idx,
            "candidates": list(candidates),
            "headcount": headcount,
            "address": cur_address,
            "final_angle": final_angle,
            "spin_id": st.session_state.spin_count,
        }
        st.session_state["_just_spun"] = True
        st.rerun()

    if st.session_state.last_result and candidates:
        res = st.session_state.last_result
        if just_spun:
            with st.spinner("룰렛이 돌아가는 중..."):
                time.sleep(3.2)
            st.rerun()

        chosen = res["chosen"]
        win_svg = chosen.get("svg") or get_menu_svg(chosen["name"], 38)

        st.markdown(
            f"""
            <div style="display:flex; align-items:center; gap:12px; background:#ECFDF5; border:1.5px solid #10B981; border-radius:12px; padding:12px 14px; margin-bottom:10px;">
                {win_svg}
                <div>
                    <div style="font-size:12.5px; color:#047857; font-weight:700;">위쪽 노란 화살표(▼) 선택 메뉴 ({res['headcount']}명 · {res['address']})</div>
                    <div style="font-size:18px; color:#064E3B; font-weight:800;">[{chosen['category']}] {chosen['name']}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(f"### 🤖 '{res['address']}' 기준 '{chosen['name']}' 전문점 추천")
        if not gemini_key:
            st.warning("Gemini API 키를 입력하면 입력한 주소와 당첨된 음식 종류를 바탕으로 전문점을 추천해줍니다.")
        else:
            with st.spinner("Gemini가 주변 전문점을 고르는 중..."):
                try:
                    rec_text = ask_gemini_for_restaurants(
                        res["address"], chosen["category"], chosen["name"], res["headcount"], gemini_key
                    )
                    st.markdown(rec_text)
                except Exception as e:
                    st.error(f"Gemini 추천 호출 중 오류가 발생했습니다: {e}")
