r"""
Render one crisp, full-file code screenshot PNG for each Assignment 2 problem script.
Outputs to: assignment 2/code_screenshots/Problem1_code.png ... Problem6_code.png
"""

import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


BASE_DIR = Path(__file__).resolve().parent
SUB_DIR = BASE_DIR.parent / "MATH502_Assignment2_Submission"
OUT_DIR = BASE_DIR / "code_screenshots"

SCRIPTS = [
    ("Problem1_Spectrum_Derivatives.m", "Problem1_code.png", "matlab"),
    ("Problem2_Surface_Shape_LSE.m", "Problem2_code.png", "matlab"),
    ("Problem3_Rectifier_Capacitor_ODE.m", "Problem3_code.png", "matlab"),
    ("Problem4_Singular_IVP_RK4.m", "Problem4_code.png", "matlab"),
    ("Problem5_Network_Delay_Optimization.m", "Problem5_code.png", "matlab"),
    ("Problem6_MNIST_MLP_Regression.py", "Problem6_code.png", "python"),
]

MATLAB_KW = {
    "function", "end", "for", "while", "if", "else", "elseif",
    "break", "continue", "return", "true", "false", "clear", "clc", "close", "all",
}
PY_KW = {
    "def", "class", "return", "if", "elif", "else", "for", "while", "in",
    "not", "and", "or", "is", "None", "True", "False", "import", "from",
    "as", "try", "except", "with", "assert", "raise", "break", "continue", "lambda",
}

C_BG = (255, 255, 255)
C_GUTTER = (248, 250, 252)
C_BORDER = (226, 232, 240)
C_HDR_BG = (241, 245, 249)
C_HDR_TXT = (30, 41, 59)
C_LINENUM = (148, 163, 184)
C_TEXT = (31, 35, 40)
C_COMMENT = (0, 128, 0)
C_STRING = (163, 21, 21)
C_KW = (0, 0, 255)
C_NUM = (9, 134, 88)


def tokenize_line(line: str, lang: str, in_docstring: bool = False):
    if lang == "python":
        # Handle triple-quoted docstring state
        stripped = line.strip()
        if in_docstring:
            if '"""' in line:
                return [(line, C_COMMENT)], False
            return [(line, C_COMMENT)], True
        if stripped.startswith('"""'):
            if stripped.count('"""') >= 2 and len(stripped) > 3:
                return [(line, C_COMMENT)], False
            return [(line, C_COMMENT)], True

    tokens = []
    if lang == "matlab":
        in_str = False
        cmt_idx = -1
        for i, ch in enumerate(line):
            if ch == "'":
                if not in_str and i > 0 and (line[i - 1].isalnum() or line[i - 1] in ")]}"):
                    continue
                in_str = not in_str
            elif ch == "%" and not in_str:
                cmt_idx = i
                break
        code_part = line if cmt_idx == -1 else line[:cmt_idx]
        cmt_part = "" if cmt_idx == -1 else line[cmt_idx:]
        kw_set = MATLAB_KW
        pattern = re.compile(r"('(?:''|[^'])*'|\b\d+(?:\.\d+)?(?:[eE][+-]?\d+)?\b|\b[A-Za-z_]\w*\b|.)")
    else:
        in_s, in_d = False, False
        cmt_idx = -1
        for i, ch in enumerate(line):
            if ch == "'" and not in_d and (i == 0 or line[i - 1] != "\\"):
                in_s = not in_s
            elif ch == '"' and not in_s and (i == 0 or line[i - 1] != "\\"):
                in_d = not in_d
            elif ch == "#" and not in_s and not in_d:
                cmt_idx = i
                break
        code_part = line if cmt_idx == -1 else line[:cmt_idx]
        cmt_part = "" if cmt_idx == -1 else line[cmt_idx:]
        kw_set = PY_KW
        pattern = re.compile(r'("(?:\\.|[^"])*"|\'(?:\\.|[^\'])*\'|\b\d+(?:\.\d+)?(?:[eE][+-]?\d+)?\b|\b[A-Za-z_]\w*\b|.)')

    for m in pattern.finditer(code_part):
        tok = m.group(0)
        if (tok.startswith("'") and len(tok) > 1) or tok.startswith('"'):
            tokens.append((tok, C_STRING))
        elif tok in kw_set:
            tokens.append((tok, C_KW))
        elif tok[0].isdigit():
            tokens.append((tok, C_NUM))
        else:
            tokens.append((tok, C_TEXT))
    if cmt_part:
        tokens.append((cmt_part, C_COMMENT))
    return tokens, False


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    font_reg = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 16)
    font_hdr = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 15)

    char_w = font_reg.getlength("M")
    line_h = 22
    hdr_h = 36
    pad_x = 18
    pad_y = 14

    for src_name, out_name, lang in SCRIPTS:
        lines = (SUB_DIR / src_name).read_text(encoding="utf-8").splitlines()
        max_len = max((len(l) for l in lines), default=80)
        num_digits = len(str(len(lines)))
        gutter_w = int(char_w * (num_digits + 3))
        img_w = int(gutter_w + pad_x * 2 + max(max_len, 82) * char_w)
        img_h = hdr_h + pad_y * 2 + len(lines) * line_h

        img = Image.new("RGB", (img_w, img_h), C_BG)
        draw = ImageDraw.Draw(img)

        draw.rectangle([0, 0, img_w, hdr_h], fill=C_HDR_BG)
        draw.line([0, hdr_h, img_w, hdr_h], fill=C_BORDER, width=1)
        draw.text((16, 8), f"{src_name}  ({len(lines)} lines)", font=font_hdr, fill=C_HDR_TXT)

        draw.rectangle([0, hdr_h + 1, gutter_w, img_h], fill=C_GUTTER)
        draw.line([gutter_w, hdr_h + 1, gutter_w, img_h], fill=C_BORDER, width=1)

        y = hdr_h + pad_y
        in_doc = False
        for idx, line in enumerate(lines, 1):
            draw.text((12, y), str(idx).rjust(num_digits), font=font_reg, fill=C_LINENUM)
            x = gutter_w + pad_x
            toks, in_doc = tokenize_line(line, lang, in_doc)
            for tok, col in toks:
                draw.text((x, y), tok, font=font_reg, fill=col)
                x += font_reg.getlength(tok)
            y += line_h

        draw.rectangle([0, 0, img_w - 1, img_h - 1], outline=C_BORDER, width=1)
        out_path = OUT_DIR / out_name
        img.save(out_path, optimize=True)
        print(f"Saved {out_name}: {img_w}x{img_h} px ({len(lines)} lines, max_col={max_len})")


if __name__ == "__main__":
    main()
