"""Where every button lives. Anything that uses AI is on the AI tab."""
from .icons import badge_icon
from .strings import STR

# short label and badge for tools that have only a menu entry
EXTRA = {
    "x.id": ("ID", "ID card", "ID কার্ড"), "x.photo": ("PP", "Passport", "পাসপোর্ট ফটো"), "x.qr": ("QR", "QR code", "QR কোড"),
    "x.bill": ("৳", "Bill", "বিল"), "x.merge_mail": ("ML", "Letters", "অনেক চিঠি"), "x.field": ("FM", "Form field", "ফর্মের ঘর"),
    "x.sign": ("SG", "Digital sign", "ডিজিটাল সই"), "x.pdfa": ("A", "PDF/A", "PDF/A"), "x.type": ("অ", "Phonetic", "ফোনেটিক"),
    "x.bijoy": ("BJ", "Bijoy", "Bijoy"), "x.toc": ("TOC", "Contents", "সূচিপত্র"), "x.link": ("LN", "Link", "লিংক"),
    "x.notes": ("NT", "Note list", "নোট তালিকা"), "x.audio": ("♪", "Audiobook", "অডিওবুক"), "x.pic": ("ED", "Edit photo", "ছবি এডিট"),
    "x.collage": ("CG", "Collage", "কোলাজ"), "x.batch": ("SZ", "Resize", "সাইজ কমান"), "x.convert": ("WM", "Watermark", "Watermark"),
    "x.scan": ("SC", "Scanner", "স্ক্যানার"), "x.watch": ("WF", "Watch folder", "Watch folder"), "x.update": ("UP", "Update", "আপডেট"),
    "x.draft": ("✎", "AI letter", "AI চিঠি"), "x.bills": ("XL", "Bill→Excel", "বিল→Excel"), "x.study": ("ST", "Study", "পড়াশোনা"),
    "x.marks": ("✓", "Check script", "খাতা দেখা"), "x.diff": ("DF", "Differences", "তফাত"), "x.rename": ("RN", "Rename", "ফাইলের নাম"),
    "x.library": ("LB", "Ask folder", "ফোল্ডারে প্রশ্ন"), "x.agent": ("AG", "AI agent", "AI এজেন্ট"), "x.local": ("OL", "Offline AI", "অফলাইন AI"),
}

STR.update({
    "rb.office": ("Office", "অফিস"), "rb.media": ("Photo and scan", "ছবি ও স্ক্যান"),
    "g.print": ("Print", "প্রিন্ট"), "g.make": ("Create", "তৈরি"), "g.form": ("Form and sign", "ফর্ম ও সই"),
    "g.bn": ("Bangla", "বাংলা"), "g.doc": ("Document", "ডকুমেন্ট"), "g.photo": ("Photo", "ছবি"), "g.auto": ("Automation", "অটো"),
    "g.ai_write": ("Write and fix", "লেখা ও সংশোধন"), "g.ai_files": ("Files", "ফাইল"), "g.ai_offline": ("Offline", "অফলাইন"),
})


def build(window, rb):
    c, t, w = window.cmd, window._tool_actions, window
    for key, (badge, en, bn) in EXTRA.items():
        STR[key + ".s"] = (en, bn)
        c[key].setIcon(badge_icon(badge, "#7c3aed" if badge != "OL" else "#0f766e"))

    def tab(key, *groups):
        layout = rb.add_tab(key)
        for title, names in groups:
            rb.group(layout, title, [c[n] if isinstance(n, str) else n for n in names])
        return layout

    tab("rb.home",
        ("grp.file", [w.a_open, w.a_save, w.a_saveas, w.a_print]),
        ("grp.select", [t["select"], t["hand"]]),
        ("grp.edit", [w.a_undo, w.a_redo, w.a_copy, w.a_find, "tl.multisearch"]),
        ("grp.view", [w.a_zin, w.a_zout, w.a_fitw, w.a_fitp, w.a_two, w.a_present]),
        ("grp.read", ["tl.read_aloud"]))
    tab("rb.edit",
        ("grp.text", [t["edit_text"], t["text"], t["whiteout"], t["replace_area"], "tl.replace"]),
        ("grp.insert", [t["image"], t["signature"], t["stamp"], w.a_signs]),
        ("grp.secure", [t["redact"], "tl.redact_apply", "tl.redact_auto"]))
    tab("rb.annotate",
        ("grp.markup", [t["highlight"], t["underline"], t["strike"], t["squiggly"]]),
        ("grp.draw", [t["note"], t["ink"], t["rect"], t["ellipse"], t["line"], t["arrow"], t["eraser"]]),
        ("g.doc", ["x.notes"]))
    pages = tab("rb.pages",
                ("grp.organize", ["pg.pick", "pg.delete", "pg.insert_blank", "pg.insert_pdf", "pg.extract", "pg.duplicate"]),
                ("grp.rotate", ["pg.rotate_ccw", "pg.rotate_cw", "pg.rotate_range"]),
                ("grp.clean", ["pg.autocrop", "pg.crop", "pg.remove_blank"]),
                ("grp.split", ["tl.merge", "tl.split", "tl.split_text"]))
    from .fixes import add_page_tools
    add_page_tools(w, rb, pages)
    tab("rb.convert",
        ("grp.from_pdf", ["tl.pdf2word", "tl.pdf2xlsx", "tl.pdf2pptx", "tl.pdf2img", "tl.extract_text", "tl.extract_images"]),
        ("grp.to_pdf", ["tl.img2pdf", "tl.office2pdf", "x.pdfa"]),
        ("grp.ocr", ["tl.ocr", "tl.ocr_text", t["ocr_region"]]),
        ("grp.batch", ["tl.batch"]))
    tab("rb.ai",
        ("grp.ai_read", [t["ai_region"], "ai.handwriting", "ai.table"]),
        ("grp.ai_understand", ["ai.summary", "ai.chat", "x.library", "x.diff", "x.study"]),
        ("g.ai_write", ["ai.fix", "x.draft", "x.marks"]),
        ("grp.translate", ["tl.translate_sel", "tl.translate_pdf"]),
        ("g.ai_files", ["x.bills", "x.rename", "x.agent"]),
        ("g.ai_offline", ["x.local"]),
        ("grp.ai_set", ["ai.settings"]))
    tab("rb.tools",
        ("grp.organize2", ["tl.compress", "tl.compress_target"]),
        ("grp.security", ["tl.protect", "tl.unprotect", "tl.flatten", "tl.compare"]),
        ("grp.mark", ["tl.watermark", "tl.header_footer", "bm.add", "x.toc", "x.link"]),
        ("g.doc", [w.a_props, "act.fav_add", "act.default_app", "x.audio", "x.update"]))
    tab("rb.office",
        ("g.print", ["x.id", "x.photo", "x.qr"]),
        ("g.make", ["x.bill", "x.merge_mail"]),
        ("g.form", ["x.field", "x.sign"]),
        ("g.bn", ["x.type", "x.bijoy"]))
    tab("rb.media",
        ("grp.scanned", ["x.scan", "pg.enhance", "pg.deskew", "pg.dewarp"]),
        ("g.photo", ["x.pic", "x.collage", "x.batch", "x.convert"]),
        ("g.auto", ["x.watch"]))
