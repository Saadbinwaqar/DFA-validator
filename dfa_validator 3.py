"""
Email & URL Validator using Deterministic Finite Automata (DFA)
Theory of Automata project — built with Python + tkinter
STRICT validation edition — Modern Cyber Dark Theme UI
"""

import tkinter as tk
from tkinter import ttk, font
import re
import math

# ─────────────────────────────────────────────
#  DFA ENGINE (Preserved)
# ─────────────────────────────────────────────

class DFA:
    """Generic DFA runner."""
    def __init__(self, states, alphabet_fn, transitions, start, accept):
        self.states = states
        self.alphabet_fn = alphabet_fn
        self.transitions = transitions
        self.start = start
        self.accept = accept

    def run(self, string):
        state = self.start
        trace = []
        for i, ch in enumerate(string):
            cat = self.alphabet_fn(ch)
            key = (state, cat)
            next_state = self.transitions.get(key, 'DEAD')
            trace.append({
                'pos': i, 'char': ch, 'category': cat,
                'from': state, 'to': next_state
            })
            state = next_state
            if state == 'DEAD':
                return False, trace
        accepted = state in self.accept
        return accepted, trace


# ─────────────────────────────────────────────
#  EMAIL DFA DEFINITION (Preserved)
# ─────────────────────────────────────────────

EMAIL_TRANSITIONS = {
    ('q0',  'ALPHA'):  'q1',
    ('q1',  'ALPHA'):  'q1',
    ('q1',  'DIGIT'):  'q1',
    ('q1',  'USCORE'): 'q2',
    ('q1',  'DOT'):    'q2',
    ('q1',  'AT'):     'q3',
    ('q2',  'ALPHA'):  'q1',
    ('q2',  'DIGIT'):  'q1',
    ('q3',  'ALPHA'):  'q4',
    ('q4',  'ALPHA'):  'q4',
    ('q4',  'DIGIT'):  'q4',
    ('q4',  'DOT'):    'q5',
    ('q4', 'HYPHEN'):  'q4h',
    ('q4h', 'ALPHA'):  'q4',
    ('q4h', 'DIGIT'):  'q4',
    ('q5',  'ALPHA'):  'q6',
    ('q6',  'ALPHA'):  'q7',
    ('q7',  'ALPHA'):  'q7',
    ('q7',  'DOT'):    'q5',
}

def email_cat(ch):
    if re.match(r'[a-zA-Z]', ch):   return 'ALPHA'
    if re.match(r'[0-9]', ch):       return 'DIGIT'
    if ch == '_':                     return 'USCORE'
    if ch == '.':                     return 'DOT'
    if ch == '@':                     return 'AT'
    if ch == '-':                     return 'HYPHEN'
    return 'OTHER'

EMAIL_DFA = DFA(
    states={'q0','q1','q2','q3','q4','q4h','q5','q6','q7','DEAD'},
    alphabet_fn=email_cat,
    transitions=EMAIL_TRANSITIONS,
    start='q0',
    accept={'q7'},
)

def strict_email_run(string):
    accepted, trace = EMAIL_DFA._raw_run(string)
    if accepted:
        parts = string.split('@')
        if len(parts) == 2:
            domain_parts = parts[1].split('.')
            tld = domain_parts[-1]
            if not (2 <= len(tld) <= 6):
                accepted = False
        if len(string) > 254:
            accepted = False
    return accepted, trace

EMAIL_DFA._raw_run = EMAIL_DFA.run
EMAIL_DFA.run = strict_email_run

EMAIL_STATES_DESC = {
    'q0':  'Start', 'q1':  'Local part', 'q2':  'After . or _',
    'q3':  'After @', 'q4':  'Domain label', 'q4h': 'After hyphen',
    'q5':  'After dot (domain)', 'q6':  'TLD char 1', 'q7':  'TLD 2+ ✓', 'DEAD':'Dead (reject)'
}

EMAIL_GRID_POS = {
    'q0':  (0, 1), 'q1':  (1, 1), 'q2':  (1, 2), 'q3':  (2, 1),
    'q4':  (3, 1), 'q4h': (3, 2), 'q5':  (4, 1), 'q6':  (5, 1), 'q7':  (6, 1)
}


# ─────────────────────────────────────────────
#  URL DFA DEFINITION (Preserved)
# ─────────────────────────────────────────────

def url_cat(ch):
    if ch == 'h':                          return 'H'
    if ch == 't':                          return 'T'
    if ch == 'p':                          return 'P'
    if ch == 's':                          return 'S'
    if re.match(r'[a-zA-Z]', ch):         return 'ALPHA'
    if re.match(r'[0-9]', ch):             return 'DIGIT'
    if ch == ':':                          return 'COLON'
    if ch == '/':                          return 'SLASH'
    if ch == '.':                          return 'DOT'
    if ch == '-':                          return 'DASH'
    if ch in '_~%':                        return 'PATH_CH'
    return 'OTHER'

URL_TRANSITIONS = {
    ('u0',  'H'):      'u1', ('u1',  'T'):      'u2', ('u2',  'T'):      'u3',
    ('u3',  'P'):      'u4', ('u4',  'S'):      'u4s', ('u4',  'COLON'): 'u5',
    ('u4s', 'COLON'): 'u5', ('u5',  'SLASH'): 'u6', ('u6',  'SLASH'): 'u7',
    ('u7',  'H'):      'u8', ('u7',  'T'):      'u8', ('u7',  'P'):      'u8',
    ('u7',  'S'):      'u8', ('u7',  'ALPHA'): 'u8', ('u8',  'H'):      'u8',
    ('u8',  'T'):      'u8', ('u8',  'P'):      'u8', ('u8',  'S'):      'u8',
    ('u8',  'ALPHA'): 'u8', ('u8',  'DIGIT'): 'u8', ('u8',  'DASH'):  'u8h',
    ('u8',  'DOT'):   'u9', ('u8',  'SLASH'): 'u12', ('u8h', 'H'):      'u8',
    ('u8h', 'T'):      'u8', ('u8h', 'P'):      'u8', ('u8h', 'S'):      'u8',
    ('u8h', 'ALPHA'): 'u8', ('u8h', 'DIGIT'): 'u8', ('u9',  'H'):      'u10',
    ('u9',  'T'):      'u10', ('u9',  'P'):      'u10', ('u9',  'S'):      'u10',
    ('u9',  'ALPHA'): 'u10', ('u10', 'H'):      'u11', ('u10', 'T'):      'u11',
    ('u10', 'P'):      'u11', ('u10', 'S'):      'u11', ('u10', 'ALPHA'): 'u11',
    ('u11', 'H'):      'u11', ('u11', 'T'):      'u11', ('u11', 'P'):      'u11',
    ('u11', 'S'):      'u11', ('u11', 'ALPHA'): 'u11', ('u11', 'SLASH'): 'u12',
    ('u11', 'DOT'):   'u9',  ('u12', 'H'):      'u12', ('u12', 'T'):      'u12',
    ('u12', 'P'):      'u12', ('u12', 'S'):      'u12', ('u12', 'ALPHA'): 'u12',
    ('u12', 'DIGIT'): 'u12', ('u12', 'SLASH'): 'u12', ('u12', 'DOT'):   'u12',
    ('u12', 'DASH'):  'u12', ('u12', 'PATH_CH'):'u12',
}

URL_DFA = DFA(
    states={f'u{i}' for i in range(13)} | {'u4s','u8h','DEAD'},
    alphabet_fn=url_cat,
    transitions=URL_TRANSITIONS,
    start='u0',
    accept={'u11', 'u12'},
)

def strict_url_run(string):
    accepted, trace = URL_DFA._raw_run(string)
    if accepted:
        try:
            rest = string.split('://')[1]
            domain_part = rest.split('/')[0]
            labels = domain_part.split('.')
            tld = labels[-1]
            if not (2 <= len(tld) <= 6 and tld.isalpha()):
                accepted = False
        except Exception:
            accepted = False
    return accepted, trace

URL_DFA._raw_run = URL_DFA.run
URL_DFA.run = strict_url_run

URL_STATES_DESC = {
    'u0':  'Start', 'u1':  'h', 'u2':  'ht', 'u3':  'htt', 'u4':  'http', 'u4s': 'https',
    'u5':  'After :', 'u6':  'First /', 'u7':  'After //', 'u8':  'Domain label',
    'u8h': 'After hyphen', 'u9':  'After dot', 'u10': 'TLD char 1', 'u11': 'TLD 2+ ✓',
    'u12': 'Path ✓', 'DEAD':'Dead (reject)'
}

URL_GRID_POS = {
    'u0':  (0,  1), 'u1':  (1,  1), 'u2':  (2,  1), 'u3':  (3,  1), 'u4':  (4,  1),
    'u4s': (4,  2), 'u5':  (5,  1), 'u6':  (6,  1), 'u7':  (7,  1), 'u8':  (8,  1),
    'u8h': (8,  2), 'u9':  (9,  1), 'u10': (10,  1), 'u11': (11, 1), 'u12': (12, 1)
}


# ─────────────────────────────────────────────
#  PHONE NUMBER DFA DEFINITION
#  Accepts three formats:
#   1. +CC-NNN-NNNNNNN   e.g. +92-300-1234567
#   2. (NNN) NNNNNNN     e.g. (042) 1234567
#   3. NNNNNNNNNNN       e.g. 03001234567  (10-11 digits)
# ─────────────────────────────────────────────

def phone_cat(ch):
    if ch == '0':              return 'ZERO'
    if re.match(r'[1-9]', ch): return 'DIGIT'
    if ch == '+':              return 'PLUS'
    if ch == '-':              return 'DASH'
    if ch == '(':              return 'LPAREN'
    if ch == ')':              return 'RPAREN'
    if ch == ' ':              return 'SPACE'
    return 'OTHER'

# States:
#  p0  = Start
#  --- Format 1: +CC-NNN-NNNNNNN ---
#  p1  = seen '+'
#  p2  = country code digit 1  (+X)
#  p3  = country code digit 2  (+XX)  [accept for 1-digit CC after dash]
#  p4  = after first '-'
#  p5  = area code d1
#  p6  = area code d2
#  p7  = area code d3
#  p8  = after second '-'
#  p9..p15 = subscriber digits 1-7  (p15 = accept)
#  --- Format 2: (NNN) NNNNNNN ---
#  p20 = seen '('
#  p21 = area d1
#  p22 = area d2
#  p23 = area d3 inside parens
#  p24 = seen ')'
#  p25 = seen space after ')'
#  p26..p32 = subscriber digits 1-7  (p32 = accept)
#  --- Format 3: plain digits 10-11 ---
#  p40..p50 = digits 1-11  (p49=10-digit accept, p50=11-digit accept)

PHONE_TRANSITIONS = {
    # Format 1 — international  +CC-NNN-NNNNNNN
    ('p0',  'PLUS'):  'p1',
    ('p1',  'DIGIT'): 'p2',  ('p1',  'ZERO'):  'p2',
    ('p2',  'DIGIT'): 'p3',  ('p2',  'ZERO'):  'p3',
    ('p2',  'DASH'):  'p4',   # 1-digit country code
    ('p3',  'DIGIT'): 'p3b', ('p3',  'ZERO'):  'p3b',  # 3-digit country code
    ('p3',  'DASH'):  'p4',   # 2-digit country code
    ('p3b', 'DASH'):  'p4',   # 3-digit country code
    ('p4',  'DIGIT'): 'p5',  ('p4',  'ZERO'):  'p5',
    ('p5',  'DIGIT'): 'p6',  ('p5',  'ZERO'):  'p6',
    ('p6',  'DIGIT'): 'p7',  ('p6',  'ZERO'):  'p7',
    ('p7',  'DASH'):  'p8',
    ('p8',  'DIGIT'): 'p9',  ('p8',  'ZERO'):  'p9',
    ('p9',  'DIGIT'): 'p10', ('p9',  'ZERO'):  'p10',
    ('p10', 'DIGIT'): 'p11', ('p10', 'ZERO'):  'p11',
    ('p11', 'DIGIT'): 'p12', ('p11', 'ZERO'):  'p12',
    ('p12', 'DIGIT'): 'p13', ('p12', 'ZERO'):  'p13',
    ('p13', 'DIGIT'): 'p14', ('p13', 'ZERO'):  'p14',
    ('p14', 'DIGIT'): 'p15', ('p14', 'ZERO'):  'p15',  # ACCEPT

    # Format 2 — (NNN) NNNNNNN
    ('p0',  'LPAREN'): 'p20',
    ('p20', 'DIGIT'):  'p21', ('p20', 'ZERO'):  'p21',
    ('p21', 'DIGIT'):  'p22', ('p21', 'ZERO'):  'p22',
    ('p22', 'DIGIT'):  'p23', ('p22', 'ZERO'):  'p23',
    ('p23', 'RPAREN'): 'p24',
    ('p24', 'SPACE'):  'p25',
    ('p25', 'DIGIT'):  'p26', ('p25', 'ZERO'):  'p26',
    ('p26', 'DIGIT'):  'p27', ('p26', 'ZERO'):  'p27',
    ('p27', 'DIGIT'):  'p28', ('p27', 'ZERO'):  'p28',
    ('p28', 'DIGIT'):  'p29', ('p28', 'ZERO'):  'p29',
    ('p29', 'DIGIT'):  'p30', ('p29', 'ZERO'):  'p30',
    ('p30', 'DIGIT'):  'p31', ('p30', 'ZERO'):  'p31',
    ('p31', 'DIGIT'):  'p32', ('p31', 'ZERO'):  'p32',  # ACCEPT

    # Format 3 — plain digits, MUST start with 0, exactly 11 digits
    ('p0',  'ZERO'):  'p40',   # only '0' can start Format 3
    ('p40', 'DIGIT'): 'p41', ('p40', 'ZERO'):  'p41',
    ('p41', 'DIGIT'): 'p42', ('p41', 'ZERO'):  'p42',
    ('p42', 'DIGIT'): 'p43', ('p42', 'ZERO'):  'p43',
    ('p43', 'DIGIT'): 'p44', ('p43', 'ZERO'):  'p44',
    ('p44', 'DIGIT'): 'p45', ('p44', 'ZERO'):  'p45',
    ('p45', 'DIGIT'): 'p46', ('p45', 'ZERO'):  'p46',
    ('p46', 'DIGIT'): 'p47', ('p46', 'ZERO'):  'p47',
    ('p47', 'DIGIT'): 'p48', ('p47', 'ZERO'):  'p48',
    ('p48', 'DIGIT'): 'p49', ('p48', 'ZERO'):  'p49',  # digit 10 (not yet accept)
    ('p49', 'DIGIT'): 'p50', ('p49', 'ZERO'):  'p50',  # ACCEPT 11-digit only
}

PHONE_DFA = DFA(
    states={f'p{i}' for i in range(51)} | {'p3b', 'DEAD'},
    alphabet_fn=phone_cat,
    transitions=PHONE_TRANSITIONS,
    start='p0',
    accept={'p15', 'p32', 'p50'},
)

PHONE_STATES_DESC = {
    'p0':  'Start',
    'p1':  'After +',
    'p2':  'CC digit 1',
    'p3':  'CC digit 2',
    'p3b': 'CC digit 3',
    'p4':  'After - (CC)',
    'p5':  'Area d1',
    'p6':  'Area d2',
    'p7':  'Area d3',
    'p8':  'After - (area)',
    'p9':  'Sub d1', 'p10': 'Sub d2', 'p11': 'Sub d3',
    'p12': 'Sub d4', 'p13': 'Sub d5', 'p14': 'Sub d6',
    'p15': 'Sub d7 ✓',
    'p20': 'After (',
    'p21': 'Area d1', 'p22': 'Area d2', 'p23': 'Area d3',
    'p24': 'After )',
    'p25': 'After space',
    'p26': 'Sub d1', 'p27': 'Sub d2', 'p28': 'Sub d3',
    'p29': 'Sub d4', 'p30': 'Sub d5', 'p31': 'Sub d6',
    'p32': 'Sub d7 ✓',
    'p40': 'Digit 1',  'p41': 'Digit 2',  'p42': 'Digit 3',
    'p43': 'Digit 4',  'p44': 'Digit 5',  'p45': 'Digit 6',
    'p46': 'Digit 7',  'p47': 'Digit 8',  'p48': 'Digit 9',
    'p49': 'Digit 10', 'p50': '11-dig ✓',
    'DEAD': 'Dead (reject)',
}

PHONE_GRID_POS = {
    # Format 1 row (y=1)
    'p0':  (0, 1), 'p1':  (1, 1), 'p2':  (2, 1), 'p3':  (3, 1), 'p3b': (3, 2),
    'p4':  (4, 1), 'p5':  (5, 1), 'p6':  (6, 1), 'p7':  (7, 1),
    'p8':  (8, 1), 'p9':  (9, 1), 'p10': (10,1), 'p11': (11,1),
    'p12': (12,1), 'p13': (13,1), 'p14': (14,1), 'p15': (15,1),
    # Format 2 row (y=3)
    'p20': (1, 3), 'p21': (2, 3), 'p22': (3, 3), 'p23': (4, 3),
    'p24': (5, 3), 'p25': (6, 3), 'p26': (7, 3), 'p27': (8, 3),
    'p28': (9, 3), 'p29': (10,3), 'p30': (11,3), 'p31': (12,3), 'p32': (13,3),
    # Format 3 row (y=5)
    'p40': (1, 5), 'p41': (2, 5), 'p42': (3, 5), 'p43': (4, 5),
    'p44': (5, 5), 'p45': (6, 5), 'p46': (7, 5), 'p47': (8, 5),
    'p48': (9, 5), 'p49': (10,5), 'p50': (11,5),
}


# ─────────────────────────────────────────────
#  CYBERPUNK / APEX DARK THEME COLORS
# ─────────────────────────────────────────────

BG          = '#0F172A'  # Deep Slate Dark
SURFACE     = '#1E293B'  # Lighter Card Slate
BORDER      = '#334155'  # Border Slate
TEXT_PRI    = '#F8FAFC'  # Ice White
TEXT_SEC    = '#94A3B8'  # Muted Gray-Blue
TEXT_HINT   = '#64748B'  # Deep Muted Gray

ACCENT_BLUE = '#38BDF8'  # Cyber Sky Blue
ACCENT_PURP = '#A855F7'  # State Purple

VALID_BG    = '#022C22'  # Deep emerald glow
VALID_MID   = '#10B981'  # Neon emerald text/border
INVALID_BG  = '#451A03'  # Deep maroon glow
INVALID_MID = '#EF4444'  # Neon ruby text/border

AMBER_BG    = '#1E1B4B'  # Active state deep purple-blue
AMBER_MID   = '#F59E0B'  # Amber active focus indicator


# ─────────────────────────────────────────────
#  GUI MODERNIZATION
# ─────────────────────────────────────────────

class ValidatorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('DFA Validator — Analytical Console')
        self.configure(bg=BG)
        self.resizable(True, True)
        self.minsize(1050, 750)

        self._last_trace    = None
        self._last_accepted = False
        self._last_dfa      = None
        self._last_desc     = None
        self._build_fonts()
        self._configure_ttk_styles()
        self._build_ui()
        self.after(100, lambda: self._validate())

    def _build_fonts(self):
        self.f_title  = font.Font(family='Segoe UI', size=18, weight='bold')
        self.f_head   = font.Font(family='Segoe UI', size=12, weight='bold')
        self.f_body   = font.Font(family='Segoe UI', size=11)
        self.f_mono   = font.Font(family='Consolas',   size=12)
        self.f_small  = font.Font(family='Segoe UI', size=10)
        self.f_badge  = font.Font(family='Segoe UI', size=10, weight='bold')
        self.f_state  = font.Font(family='Segoe UI', size=9)

    def _configure_ttk_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        # Notebook Dark Adjustments
        style.configure('Custom.TNotebook', background=BG, borderwidth=0)
        style.configure('Custom.TNotebook.Tab', font=('Segoe UI', 11, 'bold'), padding=[16, 8],
                        background=SURFACE, foreground=TEXT_SEC, borderwidth=1, lightcolor=BORDER, darkcolor=BG)
        style.map('Custom.TNotebook.Tab',
                  background=[('selected', BG)],
                  foreground=[('selected', ACCENT_BLUE)],
                  focuscolor=[('selected', BG)])

        # Treeview Dark Adjustments
        style.configure('Trace.Treeview', font=('Consolas', 11), rowheight=28,
                        background=SURFACE, fieldbackground=SURFACE, foreground=TEXT_PRI, borderwidth=0)
        style.configure('Trace.Treeview.Heading', font=('Segoe UI', 11, 'bold'),
                        background=BORDER, foreground=TEXT_PRI, relief='flat')
        style.map('Trace.Treeview', background=[('selected', BG)], foreground=[('selected', ACCENT_BLUE)])
        
        # Scrollbars
        style.configure("TScrollbar", gripcount=0, background=SURFACE, darkcolor=BG, lightcolor=BORDER, troughcolor=BG, borderwidth=0)

    def _build_ui(self):
        # Header Area
        hdr = tk.Frame(self, bg=SURFACE, highlightthickness=1, highlightbackground=BORDER)
        hdr.pack(fill='x', side='top')
        tk.Label(hdr, text='⚡ AUTOMATA CONSOLE', font=self.f_title, bg=SURFACE, fg=ACCENT_BLUE, pady=16, padx=24).pack(side='left')
        tk.Label(hdr, text='DFA Rule Verification Engine', font=self.f_body, bg=SURFACE, fg=TEXT_SEC).pack(side='left', padx=10)

        # Main Workspace Wrapper
        main_layout = tk.Frame(self, bg=BG, padx=24, pady=16)
        main_layout.pack(fill='both', expand=True)

        # Mode Selector Panel
        mode_bar = tk.Frame(main_layout, bg=BG)
        mode_bar.pack(fill='x', pady=(0, 10))
        tk.Label(mode_bar, text='TARGET PARSER:', font=self.f_head, bg=BG, fg=TEXT_SEC).pack(side='left', padx=(0, 14))
        
        self.mode = tk.StringVar(value='Email')
        for m in ('Email', 'URL', 'Phone'):
            rb = tk.Radiobutton(mode_bar, text=f" {m} Engine ", variable=self.mode, value=m,
                                font=self.f_body, bg=SURFACE, fg=TEXT_PRI, selectcolor=BG,
                                activebackground=SURFACE, activeforeground=ACCENT_BLUE,
                                highlightthickness=1, highlightbackground=BORDER, indicatoron=False,
                                padx=14, pady=4, cursor='hand2', command=self._on_mode_change)
            rb.pack(side='left', padx=4)

        # Input Card Display
        inp_card = tk.Frame(main_layout, bg=SURFACE, highlightthickness=1, highlightbackground=BORDER, padx=16, pady=14)
        inp_card.pack(fill='x', pady=(0, 12))

        self.mode_lbl = tk.Label(inp_card, text='Email Address Terminal Input', font=self.f_head, bg=SURFACE, fg=TEXT_PRI)
        self.mode_lbl.pack(anchor='w', pady=(0, 6))

        entry_row = tk.Frame(inp_card, bg=SURFACE)
        entry_row.pack(fill='x')

        self.entry_var = tk.StringVar()
        self.entry_var.trace_add('write', lambda *_: self._validate())
        
        self.entry = tk.Entry(entry_row, textvariable=self.entry_var, font=self.f_mono,
                              bg=BG, fg=TEXT_PRI, insertbackground=TEXT_PRI, relief='flat',
                              highlightthickness=1, highlightbackground=BORDER, highlightcolor=ACCENT_BLUE)
        self.entry.pack(side='left', fill='x', expand=True, ipady=10, ipadx=12)

        self.clear_btn = tk.Button(entry_row, text=' RESET ✕ ', font=self.f_badge,
                                   bg=BORDER, fg=TEXT_PRI, activebackground=BG, activeforeground=INVALID_MID,
                                   relief='flat', cursor='hand2', command=self._clear, borderwidth=0, padx=12)
        self.clear_btn.pack(side='left', padx=(10, 0), fill='y')

        self.hint_lbl = tk.Label(inp_card, text='Standard: user@example.com', font=self.f_small, bg=SURFACE, fg=TEXT_HINT)
        self.hint_lbl.pack(anchor='w', pady=(6, 0))

        # Realtime Verdict Notification Banner
        self.result_canvas = tk.Canvas(main_layout, height=56, bg=BG, highlightthickness=0)
        self.result_canvas.pack(fill='x', pady=(0, 14))

        # Modular Analysis Panels (Tabs)
        self.nb = ttk.Notebook(main_layout, style='Custom.TNotebook')
        self.nb.pack(fill='both', expand=True)

        trace_tab = tk.Frame(self.nb, bg=BG)
        self.nb.add(trace_tab, text=' 📊 COMPILER TRANSITION TRACE ')
        self._build_trace_tab(trace_tab)

        diagram_tab = tk.Frame(self.nb, bg=BG)
        self.nb.add(diagram_tab, text=' 📐 STATE TOPOLOGY MAP ')
        self._build_diagram_tab(diagram_tab)

        info_tab = tk.Frame(self.nb, bg=BG)
        self.nb.add(info_tab, text=' ⚙️ DFA RULES ')
        self._build_info_tab(info_tab)

        self._set_example()

    def _build_trace_tab(self, parent):
        cols = ('pos', 'char', 'category', 'from', 'to')
        headers = ('Position Index', 'Character Implemented', 'Lexical Category', 'Source State [From]', 'Target Destination [To]')

        frame = tk.Frame(parent, bg=BG, pady=8)
        frame.pack(fill='both', expand=True)

        self.tree = ttk.Treeview(frame, columns=cols, show='headings', style='Trace.Treeview', selectmode='none')
        widths = [120, 180, 180, 240, 240]
        for col, hdr, w in zip(cols, headers, widths):
            self.tree.heading(col, text=hdr)
            self.tree.column(col, width=w, anchor='center')

        self.tree.tag_configure('ok',   background=VALID_BG, foreground=VALID_MID)
        self.tree.tag_configure('dead', background=INVALID_BG,   foreground=INVALID_MID)
        self.tree.tag_configure('even', background=SURFACE)
        self.tree.tag_configure('odd',  background='#131D31')

        sb = ttk.Scrollbar(frame, orient='vertical', style="TScrollbar", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side='left', fill='both', expand=True)
        sb.pack(side='right', fill='y')

        self.trace_footer = tk.Label(parent, text='', font=self.f_small, bg=BG, fg=TEXT_SEC, pady=6)
        self.trace_footer.pack(anchor='w')

    def _build_diagram_tab(self, parent):
        h_frame = tk.Frame(parent, bg=BG, pady=6)
        h_frame.pack(fill='both', expand=True)

        self.diag_canvas = tk.Canvas(h_frame, bg=BG, highlightthickness=0, scrollregion=(0, 0, 1750, 900))
        v_sb = ttk.Scrollbar(h_frame, orient='vertical', style="TScrollbar", command=self.diag_canvas.yview)
        h_sb = ttk.Scrollbar(parent, orient='horizontal', style="TScrollbar", command=self.diag_canvas.xview)

        self.diag_canvas.configure(yscrollcommand=v_sb.set, xscrollcommand=h_sb.set)
        v_sb.pack(side='right', fill='y')
        self.diag_canvas.pack(side='left', fill='both', expand=True)
        h_sb.pack(fill='x')

        self.diag_canvas.bind('<Configure>', lambda e: self._draw_diagram(
            self._last_trace, self._last_accepted, self._last_dfa, self._last_desc))

    def _build_info_tab(self, parent):
        frame = tk.Frame(parent, bg=SURFACE, highlightthickness=1, highlightbackground=BORDER, padx=12, pady=12)
        frame.pack(fill='both', expand=True, pady=10)
        
        self.info_text = tk.Text(frame, font=self.f_body, bg=SURFACE, fg=TEXT_PRI, relief='flat', bd=0, wrap='word')
        self.info_text.pack(fill='both', expand=True)

    def _on_mode_change(self):
        m = self.mode.get()
        if m == 'Email':
            self.mode_lbl.config(text='Email Address Terminal Input')
            self.hint_lbl.config(text='Constraint Blueprint: user@subdomain.example.com')
        elif m == 'URL':
            self.mode_lbl.config(text='URL Web Address Target Input')
            self.hint_lbl.config(text='Constraint Blueprint: https://secure-server.domain.org/api/v1')
        else:
            self.mode_lbl.config(text='Phone Number Terminal Input')
            self.hint_lbl.config(text='Formats: +92-300-1234567  |  (042) 1234567  |  03001234567')
        self._set_example()
        self._validate()

    def _set_example(self):
        m = self.mode.get()
        if m == 'Email':
            ex = 'developer@domain.com'
        elif m == 'URL':
            ex = 'https://analytics.io/dashboard'
        else:
            ex = '+92-300-1234567'
        self.entry_var.set(ex)
        self.entry.icursor('end')

    def _clear(self):
        self.entry_var.set('')
        self.entry.focus()

    def _validate(self):
        s = self.entry_var.get()
        m = self.mode.get()
        if m == 'Email':
            dfa  = EMAIL_DFA
            desc = EMAIL_STATES_DESC
        elif m == 'URL':
            dfa  = URL_DFA
            desc = URL_STATES_DESC
        else:
            dfa  = PHONE_DFA
            desc = PHONE_STATES_DESC

        accepted, trace = dfa.run(s)
        self._update_result(accepted, s)
        self._update_trace(trace, accepted, desc)
        self._draw_diagram(trace, accepted, dfa, desc)
        self._update_info(dfa, desc, m)

    def _update_result(self, accepted, s):
        c = self.result_canvas
        c.delete('all')
        w = c.winfo_width() or 1000
        h = 56
        
        if not s:
            c.create_rectangle(0, 0, w, h, fill=SURFACE, outline=BORDER, width=1)
            c.create_text(w//2, h//2, text='[ SYSTEM IDLE — AWAITING LEXICAL STREAM INPUT ]', font=self.f_head, fill=TEXT_HINT)
            return
            
        if accepted:
            bg, stroke, msg = VALID_BG, VALID_MID, '✦ PARSING SUCCESSFUL: STRING COMPLIANT WITH FINITE AUTOMATA STRUCT'
        else:
            bg, stroke, msg = INVALID_BG, INVALID_MID, '⚡ PARSING REJECTED: STRING VIOLATES DETERMINISTIC FINITE RULES'
            
        c.create_rectangle(2, 2, w-2, h-2, fill=bg, outline=stroke, width=1.5)
        c.create_text(w//2, h//2, text=msg, font=self.f_head, fill=stroke)

    def _update_trace(self, trace, accepted, desc):
        self.tree.delete(*self.tree.get_children())
        for i, step in enumerate(trace):
            tag = 'dead' if step['to'] == 'DEAD' else ('even' if i % 2 == 0 else 'odd')
            if i == len(trace) - 1 and accepted:
                tag = 'ok'
            self.tree.insert('', 'end', values=(
                f" [{step['pos']}]",
                f" '{step['char']}'",
                step['category'],
                f" {step['from']} ({desc.get(step['from'], '?')})",
                f" {step['to']} ({desc.get(step['to'], '?')})",
            ), tags=(tag,))
        n = len(trace)
        self.trace_footer.config(text=f"Total Trace Cycle Execution Steps: {n}")

    def _draw_diagram(self, trace=None, accepted=False, dfa=None, desc=None):
        # Cache so <Configure> redraws preserve active state
        if trace is not None or dfa is not None:
            self._last_trace    = trace
            self._last_accepted = accepted
            self._last_dfa      = dfa
            self._last_desc     = desc
        else:
            trace    = self._last_trace
            accepted = self._last_accepted
            dfa      = self._last_dfa
            desc     = self._last_desc

        c = self.diag_canvas
        c.delete('all')
        m = self.mode.get()

        cur_dfa  = dfa  if dfa  else (EMAIL_DFA if m == 'Email' else (URL_DFA if m == 'URL' else PHONE_DFA))
        cur_desc = desc if desc else (EMAIL_STATES_DESC if m == 'Email' else (URL_STATES_DESC if m == 'URL' else PHONE_STATES_DESC))
        grid_map = EMAIL_GRID_POS if m == 'Email' else (URL_GRID_POS if m == 'URL' else PHONE_GRID_POS)

        active = cur_dfa.start
        if trace:
            last = trace[-1]
            active = last['to'] if last['to'] != 'DEAD' else last['from']

        padding_x = 95
        padding_y = 90
        step_x    = 115
        step_y    = 130
        R = 26

        pos = {}
        for s, (gx, gy) in grid_map.items():
            pos[s] = (padding_x + gx * step_x, padding_y + (gy - 1) * step_y)

        edge_labels = {}
        for (frm, cat), to in cur_dfa.transitions.items():
            if to != 'DEAD' and frm in pos and to in pos:
                edge_labels.setdefault((frm, to), []).append(cat)

        def draw_arrow_arc(x1, y1, x2, y2, labels, is_backwards=False, alt_route=False, color=BORDER):
            lbl_txt = ', '.join(labels)
            dx, dy  = x2 - x1, y2 - y1
            dist    = math.hypot(dx, dy)
            if dist == 0: return
            ux, uy = dx / dist, dy / dist

            if not is_backwards and not alt_route:
                sx, sy = x1 + ux * R, y1 + uy * R
                ex, ey = x2 - ux * R, y2 - uy * R
                c.create_line(sx, sy, ex, ey, fill=color, width=1.5, arrow='last', arrowshape=(9,11,4))
                mx, my = (sx + ex) / 2, (sy + ey) / 2 - 12
                c.create_text(mx, my, text=lbl_txt, font=self.f_state, fill=TEXT_SEC)
            else:
                mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                h = 55 if is_backwards else -55
                cx2, cy2 = mx - uy * h, my + ux * h

                d_start = math.hypot(cx2 - x1, cy2 - y1)
                d_end   = math.hypot(cx2 - x2, cy2 - y2)

                sx, sy = x1 + ((cx2-x1)/d_start)*R, y1 + ((cy2-y1)/d_start)*R
                ex, ey = x2 + ((cx2-x2)/d_end  )*R, y2 + ((cy2-y2)/d_end  )*R

                steps  = 20
                points = []
                for t_idx in range(steps + 1):
                    t  = t_idx / steps
                    px = (1-t)**2*sx + 2*(1-t)*t*cx2 + t**2*ex
                    py = (1-t)**2*sy + 2*(1-t)*t*cy2 + t**2*ey
                    points.append((px, py))

                flat_pts = [coord for pt in points for coord in pt]
                c.create_line(flat_pts, fill=color, width=1.5)

                lx1, ly1 = points[-2]
                lx2, ly2 = points[-1]
                ldx, ldy = lx2-lx1, ly2-ly1
                ldist    = math.hypot(ldx, ldy) or 1
                lux, luy = ldx/ldist, ldy/ldist

                a1 = (ex - lux*9 + luy*4, ey - luy*9 - lux*4)
                a2 = (ex - lux*9 - luy*4, ey - luy*9 + lux*4)
                c.create_polygon(ex, ey, a1[0], a1[1], a2[0], a2[1], fill=color, outline=color)
                c.create_text(cx2, cy2 + (14 if is_backwards else -14), text=lbl_txt, font=self.f_state, fill=TEXT_SEC)

        for (frm, to), cats in edge_labels.items():
            x1, y1 = pos[frm]
            x2, y2 = pos[to]
            is_backwards   = (x2 < x1)
            is_alt_forward = (x2 > x1 and (grid_map[to][0] - grid_map[frm][0]) > 1) or (y1 != y2 and not is_backwards)

            if frm == to:
                c.create_arc(x1-16, y1-R-24, x1+16, y1-R+4, start=340, extent=220, style='arc', outline=BORDER, width=1.5)
                c.create_line(x1+15, y1-R-4, x1+16, y1-R-2, fill=BORDER, width=1.5, arrow='last', arrowshape=(7,9,3))
                c.create_text(x1, y1-R-28, text=', '.join(cats), font=self.f_state, fill=TEXT_SEC)
            else:
                draw_arrow_arc(x1, y1, x2, y2, cats, is_backwards, is_alt_forward)

        if cur_dfa.start in pos:
            sx, sy = pos[cur_dfa.start]
            c.create_line(sx-R-40, sy, sx-R, sy, fill=ACCENT_BLUE, width=2, arrow='last', arrowshape=(9,11,4))

        for s, (x, y) in pos.items():
            is_accept = s in cur_dfa.accept
            is_active = s == active

            if is_active and accepted:
                fill, outline, tc = VALID_BG, VALID_MID, VALID_MID
            elif is_active:
                fill, outline, tc = AMBER_BG, AMBER_MID, TEXT_PRI
            elif is_accept:
                fill, outline, tc = SURFACE, ACCENT_BLUE, ACCENT_BLUE
            else:
                fill, outline, tc = SURFACE, BORDER, TEXT_SEC

            c.create_oval(x-R, y-R, x+R, y+R, fill=fill, outline=outline, width=3 if is_active else 1.5)
            if is_accept:
                c.create_oval(x-R+4, y-R+4, x+R-4, y+R-4, fill='', outline=outline, width=1)
            
            c.create_text(x, y-5, text=s, font=self.f_badge, fill=tc)
            short = cur_desc.get(s, '')
            c.create_text(x, y+9, text=short[:12], font=self.f_state, fill=TEXT_SEC if not is_active else tc)

        # Bottom Floating Legend Card — placed below the lowest state node
        max_state_y = max((y for (x, y) in pos.values()), default=200)
        lx = 30
        ly = max_state_y + R + 30  # start first circle centre here
        legend_card_top = ly - 22
        c.create_rectangle(lx-12, legend_card_top, lx+280, ly + 4*22 + 10,
                           fill=SURFACE, outline=BORDER, width=1)
        legend = [
            (AMBER_BG, AMBER_MID, 'Current Active State Evaluation'),
            (VALID_BG, VALID_MID, 'Valid Terminal Node Reached'),
            (SURFACE, ACCENT_BLUE, 'Acceptance / Final Node'),
            (SURFACE, BORDER, 'Intermediate State Node'),
        ]
        for fill, ol, lbl in legend:
            c.create_oval(lx, ly-6, lx+12, ly+6, fill=fill, outline=ol, width=1.5)
            c.create_text(lx+22, ly, text=lbl, font=self.f_state, fill=TEXT_PRI, anchor='w')
            ly += 22

        # Expand scroll region to fit all content
        content_width  = max((x for (x, y) in pos.values()), default=500) + 120
        content_height = ly + 20
        c.config(scrollregion=(0, 0, max(1750, content_width), content_height))

    def _update_info(self, dfa, desc, mode):
        t = self.info_text
        t.config(state='normal')
        t.delete('1.0', 'end')

        t.tag_configure('h',    font=self.f_head, foreground=ACCENT_BLUE, spacing3=6)
        t.tag_configure('body', font=self.f_body, foreground=TEXT_SEC, spacing1=4, lmargin1=8)
        t.tag_configure('mono', font=self.f_mono, foreground=ACCENT_PURP, background=BG, lmargin1=16, spacing1=3)

        if mode == 'Email':
            t.insert('end', '■ STABILITY BLUEPRINT: EMAIL DETERMINISTIC FINITE AUTOMATON\n\n', 'h')
            t.insert('end',
                'Syntax Template Target: local@domain.tld\n\n'
                'Enforced Rule Blueprints:\n'
                ' • The Local Part string block MUST initiate explicitly with a character from the ALPHA set [a-zA-Z].\n'
                ' • Local Core Body characters are limited exclusively to [a-zA-Z0-9], underscores, and dots.\n'
                ' • Redundant consecutive punctuation breaks (e.g. "..", "__") are illegal across all sectors.\n'
                ' • Exactly one isolated "@" delimiter is valid per string stream.\n'
                ' • Domain Labels cannot start with integers/hyphens; Hyphens are prohibited at label edges.\n'
                ' • Top-Level Domains (TLD) require explicit compliance lengths spanning exactly 2 to 6 ALPHA characters.\n'
                ' • Full string buffer length cannot exceed 254 characters.\n', 'body')
        elif mode == 'URL':
            t.insert('end', '■ STABILITY BLUEPRINT: URL DETERMINISTIC FINITE AUTOMATON\n\n', 'h')
            t.insert('end',
                'Syntax Template Target: http(s)://domain.tld[/path]\n\n'
                'Enforced Rule Blueprints:\n'
                ' • Must begin precisely with string protocols "http://" or "https://". Mixed cases are rejected.\n'
                ' • Web Domain addresses must initiate explicitly with character items from the ALPHA set.\n'
                ' • Domain Hyphen sequences are restricted entirely to internal space inside valid label bounds.\n'
                ' • Top-Level Domains (TLD) require compliance bounds between 2 and 6 purely alphabetical units.\n'
                ' • Optional sub-directory pathing captures generic safe variables: letters, numbers, /, ., -, _, ~, and %.\n', 'body')
        else:
            t.insert('end', '■ STABILITY BLUEPRINT: PHONE NUMBER DETERMINISTIC FINITE AUTOMATON\n\n', 'h')
            t.insert('end',
                'Three Accepted Format Templates:\n'
                '  Format 1 — International:  +CC-NNN-NNNNNNN  (e.g. +92-300-1234567)\n'
                '  Format 2 — Local Parens:   (NNN) NNNNNNN    (e.g. (042) 1234567)\n'
                '  Format 3 — Plain Digits:   NNNNNNNNNN[N]    (e.g. 03001234567)\n\n'
                'Enforced Rule Blueprints:\n'
                ' • Format 1 requires a leading "+" followed by 1–3 country-code digits, a hyphen, exactly 3 area-code\n'
                '   digits, a hyphen, and exactly 7 subscriber digits.\n'
                ' • Format 2 requires area code enclosed in parentheses "(NNN)", a single space, then exactly 7 digits.\n'
                ' • Format 3 accepts exactly 11 consecutive decimal digits and MUST start with 0 (e.g. 03001234567).\n'
                ' • Any character outside the allowed set (digits, +, -, (, ), space) immediately transitions to DEAD.\n'
                ' • Partial strings that exhaust the DFA in a non-acceptance state are rejected.\n', 'body')

        t.insert('end', '\n■ STATE MATRIX TRANSLATION KEY\n\n', 'h')
        for s, d in desc.items():
            accept_mark = '  [ACCEPTANCE CRITERIA]' if s in dfa.accept else ''
            start_mark  = '  [ENGINE ENTRYPOINT]'  if s == dfa.start  else ''
            t.insert('end', f"  {s:<6} ➔  {d:<30} {accept_mark}{start_mark}\n", 'mono')

        t.config(state='disabled')


# ─────────────────────────────────────────────
if __name__ == '__main__':
    app = ValidatorApp()
    app.mainloop()