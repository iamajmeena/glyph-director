"""Glyph Motions look for the Auto windows: near-black with the lime accent of the website/logo.
One place for every colour so the main panel and the line editor always match, and nothing is dark-on-dark."""
from tkinter import ttk

BG = '#111412'        # workspace
PANEL = '#191e1a'     # cards, inputs
RAISED = '#242b25'    # buttons
LINE = '#363f37'      # borders
INK = '#f2f7f0'       # text
MUTED = '#abb8ac'     # secondary text
LIME = '#b7ff32'      # accent (website --g)
GREEN = '#5bff8a'     # second accent (website --g2)
ON_LIME = '#0a1204'   # text on lime
SELECT = '#1d3a14'    # selected row
FONT = ('Segoe UI', 10)
DOCK = '#1b251b'
DOCK_LINE = '#41513b'
WELL = '#101611'
TRACK = '#40503d'
AMBER = '#ecd19d'
ERROR = '#ffaaa4'


def pixels(root, value):
    return max(1, round(root.winfo_fpixels('1i') * value / 96))


def _rounded_elements(root, style):
    """Reuse tiny nine-slice images and retain ttk's native interaction."""
    if hasattr(root, '_glyph_theme_images'):
        return
    from PIL import Image, ImageDraw, ImageTk

    images = root._glyph_theme_images = {}

    def image(radius, fill, outline):
        key = radius, fill, outline
        if key not in images:
            # A wide center slice avoids hundreds of one-pixel tile draws in Tk.
            diameter = 2 * radius + 34
            size = diameter * 3
            tile = Image.new('RGBA', (size, size))
            ImageDraw.Draw(tile).rounded_rectangle((0, 0, size - 1, size - 1), radius * 3,
                                                   fill=fill, outline=outline, width=3)
            tile = tile.resize((diameter, diameter), Image.Resampling.LANCZOS)
            images[key] = ImageTk.PhotoImage(tile, master=root)
        return images[key]

    def element(name, radius, fill, outline, states=()):
        radius = pixels(root, radius)
        variants = [(state, image(radius, face, edge)) for state, face, edge in states]
        style.element_create(name, 'image', image(radius, fill, outline), *variants,
                             border=radius + 1, padding=0, width=0, height=0,
                             sticky='nsew')

    normal = (('disabled', PANEL, LINE), ('pressed focus', '#34472e', LIME),
              ('pressed', '#34472e', '#657d51'), ('focus', RAISED, LIME),
              ('active', '#313b32', '#576557'))
    primary = (('disabled', '#35452c', '#4a5b40'), ('pressed focus', '#9bd931', INK),
               ('pressed', '#9bd931', '#9bd931'), ('focus', LIME, INK),
               ('active', '#ceff72', '#ceff72'))
    selected = (('disabled', PANEL, LINE), ('pressed focus', '#354a25', LIME),
                ('pressed', '#354a25', '#85a559'), ('focus', SELECT, LIME),
                ('active', '#2c4224', '#789959'))
    for names, token, fill, edge, states in (
        (('TButton',), 'Glyph.Button', RAISED, LINE, normal),
        (('Big.TButton', 'Apply.TButton'), 'Glyph.Primary', LIME, LIME, primary),
        (('Selected.TButton',), 'Glyph.Selected', SELECT, '#60764f', selected),
    ):
        element(token, 8, fill, edge, states)
        layout = [(token, {'sticky': 'nswe', 'border': '0', 'children': [
            ('Button.padding', {'sticky': 'nswe', 'children': [('Button.label', {'sticky': 'nswe'})]})
        ]})]
        for name in names:
            style.layout(name, layout)

    for name, token, fill, edge, radius in (
        ('Surface.TFrame', 'Glyph.Surface', PANEL, LINE, 12),
        ('Dock.TFrame', 'Glyph.Dock', DOCK, DOCK_LINE, 13),
        ('Well.TFrame', 'Glyph.Well', WELL, LINE, 10),
    ):
        element(token, radius, fill, edge)
        style.configure(name, background=fill)
        style.layout(name, [(token, {'sticky': 'nswe', 'border': '0'})])

    element('Glyph.Field', 7, WELL, LINE, (('disabled', PANEL, LINE), ('focus', WELL, LIME)))
    for name in ('TEntry', 'TCombobox'):
        original = style.layout(name)
        field_options = original[-1][1]
        if name == 'TCombobox':
            field_options['children'].insert(0, original[0])
        field_options['border'] = '0'
        style.layout(name, [('Glyph.Field', field_options)])


def apply(root):
    """Style the whole Tk application (main window and every Toplevel)."""
    root.configure(bg=BG)
    root.option_add('*TCombobox*Listbox.background', PANEL)
    root.option_add('*TCombobox*Listbox.foreground', INK)
    root.option_add('*TCombobox*Listbox.selectBackground', LIME)
    root.option_add('*TCombobox*Listbox.selectForeground', ON_LIME)
    s = ttk.Style(root)
    s.theme_use('clam')
    s.configure('.', background=BG, foreground=INK, font=FONT, bordercolor=LINE, lightcolor=LINE, darkcolor=LINE,
                troughcolor=PANEL, focuscolor=LIME, insertcolor=LIME)
    s.configure('TFrame', background=BG)
    s.configure('TLabel', background=BG, foreground=INK)
    s.configure('Muted.TLabel', background=BG, foreground=MUTED)
    s.configure('Accent.TLabel', background=BG, foreground=LIME)
    s.configure('Title.TLabel', background=BG, foreground=INK, font=('Segoe UI', 22, 'bold'))
    s.configure('Section.TLabel', background=BG, foreground=INK, font=('Segoe UI', 11, 'bold'))
    s.configure('SurfaceHeading.TLabel', background=PANEL, foreground=INK, font=('Segoe UI', 11, 'bold'))
    s.configure('Dock.TLabel', background=DOCK, foreground=INK, font=('Segoe UI', 11, 'bold'))
    s.configure('DockDetail.TLabel', background=DOCK, foreground=MUTED, font=('Segoe UI', 9))
    s.configure('Percentage.TLabel', background=DOCK, foreground=LIME, font=('Consolas', 17, 'bold'))
    s.configure('Card.TFrame', background=PANEL, relief='flat', borderwidth=0)
    s.configure('LookCard.TFrame', background=PANEL, bordercolor=LINE, relief='solid', borderwidth=1)
    s.configure('SelectedCard.TFrame', background=SELECT, bordercolor='#88b34d', relief='solid', borderwidth=1)
    s.configure('Card.TLabel', background=PANEL, foreground=MUTED)
    s.configure('TButton', padding=(14, 8), background=RAISED, foreground=INK, bordercolor=LINE, relief='flat')
    s.map('TButton', background=[('active', '#1b2a1e'), ('disabled', PANEL)], foreground=[('disabled', MUTED)],
          bordercolor=[('active', LIME)])
    s.configure('Big.TButton', padding=(18, 11), background=LIME, foreground=ON_LIME, font=('Segoe UI', 11, 'bold'),
                bordercolor=LIME)
    s.map('Big.TButton', foreground=[('disabled', '#c3d5b3')])
    s.configure('Selected.TButton', foreground=LIME)
    s.configure('Apply.TButton', padding=(18, 9), background=LIME, foreground=ON_LIME, font=('Segoe UI', 10, 'bold'),
                bordercolor=LIME)
    s.map('Apply.TButton', background=[('active', GREEN), ('disabled', '#33421f')])
    for name in ('TEntry', 'TSpinbox', 'TCombobox'):
        s.configure(name, fieldbackground=WELL, background=WELL, foreground=INK, insertcolor=LIME,
                    bordercolor=LINE, lightcolor=LINE, darkcolor=LINE, arrowcolor=LIME, padding=5,
                    selectbackground=LIME, selectforeground=ON_LIME)
        s.map(name, fieldbackground=[('readonly', WELL), ('disabled', PANEL)], foreground=[('disabled', MUTED)],
              bordercolor=[('focus', LIME)])
    s.configure('Treeview', background=PANEL, fieldbackground=PANEL, foreground=INK, rowheight=26, borderwidth=0)
    s.map('Treeview', background=[('selected', SELECT)], foreground=[('selected', LIME)])
    s.configure('Treeview.Heading', background=RAISED, foreground=LIME, font=('Segoe UI', 10, 'bold'), relief='flat',
                padding=6)
    s.map('Treeview.Heading', background=[('active', '#1b2a1e')])
    s.configure('Horizontal.TProgressbar', background=LIME, troughcolor=PANEL, bordercolor=LINE, lightcolor=LIME,
                darkcolor=LIME)
    s.configure('Vertical.TScrollbar', background=RAISED, troughcolor=PANEL, arrowcolor=LIME, bordercolor=LINE)
    _rounded_elements(root, s)
    return s
