#!/usr/bin/env python3
"""Build the styled Katahdin Echo User Guide as HTML for Google Docs import."""
import html, sys

NAVY = "#0f3b4c"; TEAL = "#0e8f8a"; GREEN = "#2fc484"; DGREEN = "#0e8f63"
ORANGE = "#f28c28"; SOFT = "#f3f8f8"; LINE = "#dfe7ea"; MUTED = "#5a6b72"
INK = "#14232b"; MINT = "#e9f7f0"; WARM = "#fff4e8"; LILAC = "#f1eafa"; PURPLE = "#4b2f7a"
FONT = "Inter"
IMG = "https://raw.githubusercontent.com/toothdoc17-ui/katahdin-dental/main/guide/"
NEW = "https://raw.githubusercontent.com/toothdoc17-ui/toothdoc17-ui.github.io/63dd9d1e1669a30e3592aab27db5dcc26efae6eb/user-guide-build/img/"
ICON = "https://toothdoc17-ui.github.io/assets/katahdin-icon.jpg"

out = []
def w(s): out.append(s)

def inline(s):
    """Escape, then turn **x** into bold spans."""
    s = html.escape(s, quote=False)
    parts = s.split("**")
    r = []
    for i, p in enumerate(parts):
        r.append(f'<b>{p}</b>' if i % 2 else p)
    return "".join(r)

P = f'font-family:{FONT};font-size:10.5pt;line-height:1.45;color:{INK};margin:0 0 7pt 0'

def p(t, style=""):
    w(f'<p style="{P};{style}">{inline(t)}</p>')

def bullets(items, color=INK):
    w('<ul style="margin:0 0 8pt 0">')
    for it in items:
        w(f'<li style="font-family:{FONT};font-size:10.5pt;line-height:1.45;color:{color};margin:0 0 4pt 0">{inline(it)}</li>')
    w('</ul>')

def steps(items):
    w('<ol style="margin:0 0 8pt 0">')
    for it in items:
        w(f'<li style="font-family:{FONT};font-size:10.5pt;line-height:1.45;color:{INK};margin:0 0 5pt 0">{inline(it)}</li>')
    w('</ol>')

def spacer(pt=6):
    w(f'<p style="font-size:{pt}pt;line-height:1;margin:0">&nbsp;</p>')

def section(mark, title, sub, color=NAVY, newpage=True):
    """Numbered badge + heading, like the Sherpa report's section heads."""
    if newpage:
        w('<p style="page-break-before:always;font-size:2pt;line-height:1;margin:0">&nbsp;</p>')
    else:
        spacer(8)
    w('<table style="border-collapse:collapse;width:100%;border:none"><tr>'
      f'<td style="width:30pt;background:{color};border:none;padding:6pt 0;vertical-align:middle;text-align:center">'
      f'<p style="font-family:{FONT};font-size:14pt;font-weight:bold;color:#ffffff;text-align:center;margin:0">{html.escape(mark)}</p></td>'
      f'<td style="border:none;padding:2pt 0 2pt 10pt;vertical-align:middle">'
      f'<h1 style="font-family:{FONT};font-size:17pt;font-weight:bold;color:{NAVY};margin:0">{html.escape(title)}</h1>'
      f'<p style="font-family:{FONT};font-size:9.5pt;color:{MUTED};margin:0">{html.escape(sub)}</p></td>'
      '</tr></table>')
    # thin green-to-orange rule under the heading
    w('<table style="border-collapse:collapse;width:100%;border:none"><tr>'
      f'<td style="background:{GREEN};border:none;padding:0;height:3pt"><p style="font-size:2pt;line-height:1;margin:0">&nbsp;</p></td>'
      f'<td style="background:{TEAL};border:none;padding:0;height:3pt"><p style="font-size:2pt;line-height:1;margin:0">&nbsp;</p></td>'
      f'<td style="background:{ORANGE};border:none;padding:0;height:3pt"><p style="font-size:2pt;line-height:1;margin:0">&nbsp;</p></td>'
      '</tr></table>')
    spacer(6)

def h2(t):
    w(f'<h2 style="font-family:{FONT};font-size:13pt;font-weight:bold;color:{TEAL};margin:12pt 0 5pt 0">{html.escape(t)}</h2>')

def callout(label, body, kind="info"):
    bg, edge, lab = {"info": (SOFT, TEAL, TEAL), "good": (MINT, DGREEN, DGREEN),
                     "warn": (WARM, ORANGE, "#c2410c"), "sherpa": (LILAC, "#7b4fc0", PURPLE)}[kind]
    w('<table style="border-collapse:collapse;width:100%;margin:4pt 0 8pt 0"><tr>'
      f'<td style="background:{bg};border-left:4pt solid {edge};border-top:none;border-right:none;border-bottom:none;padding:8pt 12pt">')
    w(f'<p style="font-family:{FONT};font-size:8pt;font-weight:bold;letter-spacing:1.5pt;color:{lab};margin:0 0 4pt 0">{html.escape(label.upper())}</p>')
    for b in body:
        if isinstance(b, list):
            w('<ul style="margin:0">')
            for it in b:
                w(f'<li style="font-family:{FONT};font-size:10.5pt;line-height:1.45;color:{INK};margin:0 0 3pt 0">{inline(it)}</li>')
            w('</ul>')
        else:
            w(f'<p style="font-family:{FONT};font-size:10.5pt;line-height:1.45;color:{INK};margin:0 0 3pt 0">{inline(b)}</p>')
    w('</td></tr></table>')

def table(head, rows, widths=None, headbg=NAVY):
    w('<table style="border-collapse:collapse;width:100%;margin:4pt 0 10pt 0">')
    w('<tr>')
    for i, h in enumerate(head):
        wd = f'width:{widths[i]};' if widths else ''
        w(f'<td style="{wd}background:{headbg};border:1pt solid {headbg};padding:5pt 8pt">'
          f'<p style="font-family:{FONT};font-size:9.5pt;font-weight:bold;color:#ffffff;margin:0">{html.escape(h)}</p></td>')
    w('</tr>')
    for n, r in enumerate(rows):
        bg = SOFT if n % 2 else "#ffffff"
        w('<tr>')
        for i, c in enumerate(r):
            wd = f'width:{widths[i]};' if widths else ''
            fw = "font-weight:bold;color:%s;" % NAVY if i == 0 else f"color:{INK};"
            cells = c if isinstance(c, list) else [c]
            w(f'<td style="{wd}background:{bg};border:1pt solid {LINE};padding:5pt 8pt;vertical-align:top">')
            for cc in cells:
                w(f'<p style="font-family:{FONT};font-size:10pt;line-height:1.4;{fw}margin:0 0 2pt 0">{inline(cc)}</p>')
            w('</td>')
        w('</tr>')
    w('</table>')

def shot(name, wpt, hpt, caption):
    w('<table style="border-collapse:collapse;width:100%;margin:4pt 0 10pt 0"><tr>'
      f'<td style="background:{SOFT};border:1pt solid {LINE};padding:8pt;text-align:center">'
      f'<p style="text-align:center;margin:0"><img src="{name if name.startswith('http') else IMG + name}" width="{int(wpt*4/3)}" height="{int(hpt*4/3)}" style="width:{wpt}pt;height:{hpt}pt"></p>')
    if caption:
        w(f'<p style="font-family:{FONT};font-size:9pt;font-style:italic;color:{MUTED};text-align:center;margin:5pt 0 0 0">{html.escape(caption)}</p>')
    w('</td></tr></table>')

def flow(stepsl):
    """Horizontal workflow: numbered boxes with arrows between."""
    w('<table style="border-collapse:collapse;width:100%;margin:4pt 0 10pt 0"><tr>')
    cols = [GREEN, "#5fb36a", "#c99a3c", ORANGE]
    for i, (t, d) in enumerate(stepsl):
        c = cols[i % len(cols)]
        w(f'<td style="background:{c};border:2pt solid #ffffff;padding:8pt;vertical-align:top;width:24%">'
          f'<p style="font-family:{FONT};font-size:8pt;font-weight:bold;letter-spacing:1pt;color:#ffffff;margin:0">STEP {i+1}</p>'
          f'<p style="font-family:{FONT};font-size:11pt;font-weight:bold;color:#ffffff;margin:2pt 0 3pt 0">{html.escape(t)}</p>'
          f'<p style="font-family:{FONT};font-size:9pt;line-height:1.35;color:#ffffff;margin:0">{html.escape(d)}</p></td>')
    w('</tr></table>')

def card(title, kicker, body_fn, edge=TEAL):
    w(f'<p style="font-family:{FONT};font-size:8pt;font-weight:bold;letter-spacing:1.5pt;color:{edge};margin:12pt 0 0 0">{html.escape(kicker.upper())}</p>')
    w(f'<h2 style="font-family:{FONT};font-size:13pt;font-weight:bold;color:{NAVY};margin:1pt 0 6pt 0">{html.escape(title)}</h2>')
    body_fn()

# ---------------------------------------------------------------- document
w('<html><head><meta charset="utf-8"><title>Katahdin User Guide</title></head><body>')

# Cover
w('<table style="border-collapse:collapse;width:100%"><tr>'
  f'<td style="background:{NAVY};border:1pt solid {NAVY};padding:16pt 6pt 16pt 18pt;width:80pt;vertical-align:middle">'
  f'<p style="margin:0"><img src="{ICON}" width="96" height="96" style="width:72pt;height:72pt"></p></td>'
  f'<td style="background:{NAVY};border:1pt solid {NAVY};padding:16pt 18pt 16pt 10pt;vertical-align:middle">'
  f'<p style="font-family:{FONT};font-size:8.5pt;font-weight:bold;letter-spacing:2.5pt;color:#7fe0c8;margin:0">KATAHDIN  ·  USER GUIDE</p>'
  f'<p style="font-family:Unbounded;font-size:26pt;font-weight:bold;color:#ffffff;margin:4pt 0 2pt 0">Katahdin Echo</p>'
  f'<p style="font-family:{FONT};font-size:11pt;color:#ffffff;margin:0 0 8pt 0">Voice Charting and Chart Note Creator</p>'
  f'<p style="font-family:{FONT};font-size:10.5pt;font-weight:bold;font-style:italic;color:{ORANGE};margin:0">Chart Less. Document Better. Practice at a Higher Level... Live More.</p>'
  '</td></tr>'
  f'<tr><td colspan="2" style="background:{TEAL};border:1pt solid {TEAL};padding:6pt 18pt">'
  f'<p style="font-family:{FONT};font-size:9.5pt;font-weight:bold;color:#ffffff;margin:0">Version 3.59  ·  December 21, 2026  ·  For doctors and assistants</p></td></tr>'
  '</table>')
w('<table style="border-collapse:collapse;width:100%;border:none"><tr>'
  f'<td style="background:{GREEN};border:none;padding:0"><p style="font-size:3pt;line-height:1;margin:0">&nbsp;</p></td>'
  f'<td style="background:{ORANGE};border:none;padding:0"><p style="font-size:3pt;line-height:1;margin:0">&nbsp;</p></td>'
  '</tr></table>')
spacer(8)

# Family table
table(["Part of Katahdin", "What it does"], [
    ["Echo", "Voice charting. Record the visit; get a legal-friendly chart note in minutes. This guide covers Echo."],
    ["Ryver", "Treatment planning: the Ryver Diagnostic Treatment Process. In Echo it opens from Chart Tools as Ryver Dental Treatment Planning (Diagnostic and Treatment Strategy Report), powered by Dental Sherpa."],
    ["Cairn", "The AI-powered assistant for the whole office. Ask Cairn is in the side menu."],
    ["Dental Sherpa", "The clinical intelligence that powers the whole suite and guides you along the way, created by a Master of the Academy of General Dentistry (MAGD) with 20 years of experience in guiding dentists to a higher level of clinical care, and updated over time."],
], widths=["26%", "74%"], headbg=TEAL)

# What's new
section("★", "What's New", "Version 3.59 and earlier releases", color=ORANGE, newpage=False)
callout("New in 3.59", [[
    "**Cue Card Mode is the default.** Echo now starts every doctor in Cue Card Mode: the cue card and live checklist as guidance, with no cue required to save. Everyone was switched once; after that, your own pick in Recorder Settings stays. Lawyer Mode is one tap away.",
    "**A tighter cue card.** Cues sit closer together, and a covered cue hides its \"say\" line, so there is less scrolling.",
    "**Boxes tick at 100%.** A keyword alone no longer ticks a cue. It ticks when what you said covers the cue, and shows its percentage and what's missing until then.",
    "**New and better cues.** Concerns Since Last Visit (in the patient's own words), and Patient Name now asks for the first and last name.",
    "**Patient summaries.** Dental IQ is now 1 (Simple) to 5 (Advanced), and a new Personality choice (Driver, Analytical, Amiable, Expressive) sets how long and detailed the letter is.",
    "**Faster results.** The page checks for your transcript and note every 5 seconds for the first 6 minutes.",
    "**Wording.** Perio diagnoses now say 2017 AAP classification.",
]], kind="good")
shot(NEW + "359-feature-level.png", 360, 62, "Choose Your Feature Level, with Cue Card Mode picked (the default).")
table(["Version", "What changed"], [
    ["3.58", [
    "**The Treatment Planning Climb.** Ryver now opens on seven base camps, from the patient presenting with problems to treatment starting. Hover over (or tap) a camp to see why it matters.",
    "**A cleaner Ryver bar.** The Home button is gone. The bar reads + New Patient Case, Resume case, Branding, Treatment Planning Auxiliaries, Upload Fee Schedule and Doctor Settings, with Return to Main Screen on the right.",
    "**Defaults live in Doctor Settings.** Set your default directives for every new case right in the Doctor Settings pop-up. Every new case starts from them, and you can still change any directive on a single case.",
    "**Where the recommended strategy goes.** Second to last is the default because of the decoy effect (Dan Ariely, Predictably Irrational). Tap the (i) for why.",
    "**Exams and training.** Exams included at each level now has a None (skip these exams) row and an Aesthetic analysis row. Advanced training is a grid of courses, and NECADE is no longer listed there (it stays a dental influencer choice).",
    ]],
        ["3.57", [

    "**Ryver.** Treatment planning is now called Ryver: Ryver · Dental Treatment Planning · powered by Dental Sherpa. That covers the button, the Chart Tools card and link, and the report footers. In Your Records by Date, Sherpa Plans is now Ryver Treatment Plans. Dental Sherpa stays as the clinical intelligence and mentor behind everything.",
    "**New subtitle.** Echo is now the Voice Charting and Chart Note Creator.",
    "**One email address.** Every email address in the app, including Submit Feedback, is now hello@katahdindental.com.",
    "**A friendlier first login.** Your doctor settings page opens with \"Welcome, Dr. X. Before our first hike up Katahdin together, let's prepare a few things.\" You don't have to change anything; it's your one guided chance to explore the defaults, and everything can be edited later from the menu.",

    ]],
    ["3.56", [

    "**Straight to work.** Echo now opens right on the Set Up, Record and Results steps. The staircase picture and the Chart Less pitch moved to the Echo page of the Katahdin website.",
    "**A softer look.** The background is a soft mint-to-sand gradient with a faint mountain ridge instead of white.",
    "**Phones.** The Submit Feedback tab hides while a pop-up is open.",
    "**Doctor bar.** It no longer says a login screen is coming.",

    ]],
    ["3.55", [

    "**Log out.** Log out replaces Switch Doctor. On the website it goes back to Doctor Login on the Katahdin front page.",
    "**Your doctor settings page.** Picking your name at Doctor Login on the front page opens your settings page: a welcome banner with all your Doctor Preferences and Recorder Settings, and **Save All Settings**, which saves them to your account.",
    "**Beta login.** Username and password login is built in, and stays off until the first doctor login is created.",

    ]],
    ["3.54", [

    "**Echo.** The voice charting product is now called Echo. Katahdin is the name of the whole suite: Echo, Ryver, Cairn and Dental Sherpa. New tagline: Chart Less. Document Better. Practice at a Higher Level... Live More.",
    "**Pick your doctor at the top of the page.** Please Select Doctor shows \"Logged in as Dr. X\". Logging in on the Katahdin front page (the suite website) picks you in Echo too.",
    "**Settings follow the doctor.** Doctor settings are saved to the doctor's name in the cloud whenever they change, so they follow you to any computer or browser.",
    "**Email options.** Email buttons open Gmail first, with Outlook on the Web and Copy Email as other options.",
    "**Echo Document List.** The Patient Document List is now the Echo Document List, and it loads faster.",
    "**Dental Sherpa** no longer shows \"still under construction\" notices.",
    "**Katahdin link.** The Katahdin word at the top of the side menu opens the suite website.",
    "**Submit Feedback.** A navy tab on the right edge of every screen opens a short feedback note in Gmail, with Outlook on the Web and Copy Email as other ways.",

    ]],
    ["3.53", [

    "**Compliance first.** The page opens with Chart Less. Document Better. Live More., and step 3 reads Legal-friendly chart note ready in minutes. The (i) tips are short paragraphs, one idea each, and the header no longer overlaps at any window size.",
    "**New record button.** Tap the circle to start, the two bars to pause, the circle again to keep recording, and Stop and Save to finish. At Stop, each missing required item can be added (type or dictate) or marked N/A, one at a time. A Hands-Free Commands button in the Recording box lists every voice command.",
    "**Doctor Preferences.** Note Templates and Prompts is back (Katahdin default template for each appointment type, plus your own prompts), Verbal Shortcuts in sections with trigger words and Add All, and Action Words as a table with new phrases. Settings now say they are saved to the doctor's account.",
    "**Your Records by Date.** References now lists recordings, transcripts, chart notes, perio charts, sticky notes and Sherpa plans by date and time. The Dental Analogies Guide is in Chart Tools. iPhone Shortcut Setup is simpler: the shortcut opens this page in Chrome with your Provider picked. Ways to Record (PDF) is under the Microphone setting.",
    "**Dental Sherpa.** The Treatment Planning Climb, a Final Treatment Plan, perio chart picture upload, Material selection defaults and Problem List Cues.",

    ]],
    ["3.52", "The new Katahdin Dental Efficiency Suite website (toothdoc17-ui.github.io) links straight into the recorder's tools. Its Open the Tool links open Dental Sherpa, the Digital Sticky Note Vault, PIE Sheets for Patients, Perio Chart by Voice, Add to an Earlier Note or Dental Auxiliaries in their pop-ups, and Open Cairn Tools opens the Dental Efficiency Suite menu."],
    ["3.51", "More orange on the Recording box. Orange now fills half its border, with a warmer tint inside."],
    ["3.50", "Choose Your Feature Level (Simple Mode, Cue Card Mode, Lawyer Mode) in three purples, in Recorder Settings (renamed from Settings). Doctor Preferences adds Action Words, Appointment Types, Cue Card Settings, Note Templates and Verbal Shortcuts. The Appointment Type list now lets the page scroll and leaves room below it. The Recording box and cue card have a green-to-orange border. The Before You Start line is gone."],
    ["3.49", "A side menu on the left (tap Menu at the top left on phones) with Settings, Doctor Preferences, Other Ways to Upload, Dental Efficiency Suite and References. Each opens in a pop-up while the recorder stays open behind it, and a recording keeps going. More Tools is now the Dental Efficiency Suite, with Dental Sherpa first, the Digital Sticky Note Vault, the Patient Document List (the archive) and PIE Sheets for Patients (it replaces the Patient Document Manager). The page opens with a new welcome, Chart Less. Live More."],
    ["3.48", "The HIPAA Compliance Filter. Each doctor can turn it on or off in Doctor Preferences (side menu)."],
    ["3.45 to 3.47", "Choose how much of the page you see (Set Up, How Deep Do You Want to Go?). Surgical Defaults for implants and surgery, with antibiotic and pharmacy reminders on surgical cue cards. Emailing a Patient Summary shows Sending…, then the time it was sent, or Try Again, with a short send history. Saved times show AM and PM. A new provider, Dr. Glinko, listed under Prodigal Dentists. Pop-ups hold the page still behind them. The page and this guide now say PMS (your practice management software)."],
    ["3.40 to 3.42", "Sturdier uploads, Reset Patient beside Pause, Tie Up Loose Ends: Reminder Setup, Dental IQ, and a Patient Document List that finds the dated Drive folders."],
    ["Earlier", [
        "**Select DX** on every cue card: tap standard diagnoses (with an optional tooth number) and they go into the chart note.",
        "**Procedure steps** on every procedure card (for example instrumentation and obturation for root canals), plus caries risk and restoration condition on exams.",
        "**Long recordings** (45 minutes and more) upload in pieces, so they reach Google Drive reliably.",
        "**Appointment Type picker in sections** (General, Exams, Hygiene, Restorative, Surgery, Endo, Acadia, Consults). Check more than one type to make one combined cue card and one chart note.",
        "**New appointment types:** Basic SOAP Note Framework, Basic ATEN Note Framework, Surgical Extractions, Delivery of Orthotic, Delivery of Mandibular Advancement Device, Orthotic Adjustment, Adult Prophy, Child Prophy, hygiene visits and consults.",
        "**Results (Output):** Patient Summary, Insurance Narrative, Add CDT Codes and Letter of Medical Necessity, plus Email Summary to Patient.",
        "**Digital Sticky Notes** for loose ends, and a **Patient Document List** of recent visits.",
        "**More Tools:** Dental Sherpa, Perio Chart by Voice, Add to an Earlier Note, PIE Sheets for Patients and Dental Auxiliaries (now the Dental Efficiency Suite).",
        "**Safer recording:** the screen stays on while recording and saving, and a recording that doesn't reach Google Drive is kept on the device until it does.",
        "**Cue cards:** Customize Cue Settings, Print Cue Card, and a chance to add missed items at Stop.",
        "**File names** read \"Patient - Appointment Type - date\".",
    ]],
], widths=["18%", "82%"])

# How it works
section("i", "How It Works", "From the operatory to your PMS", color=TEAL)
p("Most dental voice tools just listen and transcribe. Katahdin Echo guides you through each appointment, cue by cue, for maximum medical-legal compliance, then drafts the chart note with maximum customization.")
flow([
    ("Record", "Tap record and talk through the visit. The cue card keeps you on track."),
    ("Save and transcribe", "The audio is saved to the doctor's Google Drive and transcribed."),
    ("Chart note", "A legal-friendly chart note is drafted and filed by date."),
    ("Review and paste", "Check the note, fix anything by typing or voice, paste it into your PMS."),
])
p("The page has three numbered parts, top to bottom: **1 Set Up**, **2 Record**, **3 Results**. Everything else lives in the side menu on the left (on phones and small screens, tap Menu at the top left): Recorder Settings, Doctor Preferences, Other Ways to Upload, Chart Tools, References and Ask Cairn. Each one opens in a pop-up over the recorder, and a recording keeps going while it is open. The Katahdin word at the top of the side menu opens the suite website.")
shot(NEW + "357-home.png", 400, 250, "The Echo page opens straight on Set Up, Record and Results, with the side menu on the left.")
callout("Good to know before you start", [[
    "**Use Google Chrome only**, on computers, iPhones and iPads. Other browsers, including Safari, are not supported yet.",
    "**Bookmark the page** on every operatory computer (the Bookmark button at the top right; in Chrome press Ctrl+D, or Cmd+D on a Mac).",
    "**How to Use** at the top right opens this guide.",
    "Katahdin is in beta testing. Every patient signs the Katahdin HIPAA consent before recording.",
]], kind="info")
callout("Your responsibility", ["Katahdin cue cards are a documentation guide, not legal advice. The treating dentist remains responsible for every chart note."], kind="warn")

# 1 Set Up
section("1", "Set Up", "Pick the doctor and the visit")
p("Pick your doctor in **Please Select Doctor** at the top of the page, then choose an **Appointment Type**. Everything else is already set; change it only if needed. Tap any (i) for a short explanation.")
shot(NEW + "354-setup.png", 400, 61, "Set Up with the usual settings.")
table(["Required", "What it does"], [
    ["Doctor (Please Select Doctor)", ["At the top of the page. Once picked it reads \"Logged in as Dr. X\" with **Log out**, which takes you back to Doctor Login on the Katahdin front page. Or log in once on the Katahdin front page, and every product knows who you are.", "Everything on the page follows this doctor: the audio, transcript and chart note go to this doctor's Google Drive folders, and saved settings follow the doctor to any computer or browser."]],
    ["Appointment Type", "Picks the cue card and the note format (ATEN for clinical visits, SOAP for exams, Acadia TMD and airway visits). Tap a section to open it and check the type. Check more than one for a combined visit: you get one cue card and one chart note. Tap **Done** to close the list."],
], widths=["26%", "74%"])
shot("02-type-picker.png", 220, 339, "Tap a section, then check the visit type.")
h2("Rows some visit types add")
table(["Row", "When it shows"], [
    ["Limited Exam Reason (required)", "For Limited Exams. The reason goes on the cue card and in the file name."],
    ["Cue Card Detail", "Advanced, Moderate or Simple, for Acadia TMD and airway visits."],
    ["Sleep Apnea Diagnosed?", "For Acadia TMD and airway visits. \"No\" adds the assistant screen with STOP-BANG."],
], widths=["32%", "68%"])
shot(NEW + "357-doctor-settings.png", 300, 338, "Your doctor settings page: every preference in one place, then Save All Settings.")
h2("Main page")
table(["Setting", "What it does"], [
    ["Date of Service", "Today, unless you are writing up an earlier visit."],
], widths=["30%", "70%"])
h2("Recorder Settings (side menu)")
table(["Setting", "What it does"], [
    ["Microphone", "Which microphone this computer records from. Volume is set in the computer's sound settings. Ways to Record (PDF) is here too."],
    ["Live Compliance Check (on)", "Ticks off cue card items as they are said."],
    ["Cue Cards (on)", "Turn off to show the recorder alone."],
    ["Skip Silence (Coming soon)", "Shown in yellow and turned off while it is being improved."],
    ["Hands-Free Voice Commands (always on)", "See Hands-free voice commands under 2 Record."],
    ["Choose Your Feature Level", ["**Simple Mode** is just you and the recorder.", "**Cue Card Mode** (the default) adds voice recording with a live, interactive checklist: cue cards, the live compliance check and the check at Stop. Cues are guidance; none are required.", "**Lawyer Mode** has all the bells and whistles for maximum compliance, including Select DX, Customize and Print, Digital Sticky Notes and Surgical Defaults. The three boxes are light, medium and deep purple."]],
], widths=["30%", "70%"])
h2("Doctor Preferences (side menu)")
table(["Setting", "What it does"], [
    ["Action Words", "A table of Action and Action Word(s): Echo pause, resume and stop and save at the top, then Create a To-Do Item (goes to the Digital Sticky Note Vault), email reminder, next visit, lab case, call back tonight, refer to and order. These are the phrases you can say to make something happen, such as \"create action item\" for a Digital Sticky Note. When someone says \"email patient summary\", the Email Summary to Patient box in Results turns light yellow as a reminder. Turn the reminder off or add your own phrases."],
    ["Verbal Shortcuts", ["Sections for Anesthesia, Exams and Radiographs, Hygiene, Restorative, Crowns and Bridges, Endo, Surgery, Sutures, Post-Op Meds and My Own. Each shortcut lists When I say (trigger words, one per line) and Write it as. Add All adds a section's standard shortcuts; Restore Default puts one back.", "For example \"lido\" or \"lido red\" writes 2% lidocaine with 1:100,000 epinephrine; \"articaine\", \"Septocaine\" or \"arti gold\" means 1:100,000, and \"arti silver\" or \"Septocaine silver\" means 1:200,000. Find Other Bonds lists common adhesives."]],
    ["Note Templates and Prompts", ["Pick a Category, then an Appointment type. The box opens on that type's Katahdin default template, which went through a medical-legal best-practice review, so customizing is strongly discouraged. You can edit it, paste or drag in a Word or text file, Clear Template (it asks first) or Use Katahdin Default.", "A prompt tells the AI how to think about the visit; a template decides how the note looks: Transcript, then Prompts, then Template, then Chart Note. Katahdin's own prompts always run first, so required items can't be removed."]],
    ["Appointment Types", "Each doctor's own list, by section. Show or hide a type, rename it, add a type (it is written up like the type it is based on), or archive one. Archived types can be restored. The Appointment Type list then shows only that doctor's types."],
    ["Cue Card Settings", "Every appointment type in one list. Pick one to open its Customize Cue Settings."],
    ["Digital Sticky Note (on)", "After Stop, Katahdin asks if you want a reminder about this patient. Email me summary of open loops sets how often you get the reminder email (it never names the patient)."],
    ["Reminder Contacts", "Edit Contacts saves the doctor's email and a list of assistants and staff for each doctor."],
    ["Surgical Defaults", "Edit Defaults, in Lawyer Mode: each doctor's usual osteotomy drilling, implant insertion, pre-op antibiotic, post-op antibiotic and post-op rinse. They go into the note only when you say \"standard protocol\", \"standard antibiotics\" or \"standard drilling\" while recording. Anything you say differently wins."],
], widths=["26%", "74%"])
callout("Saved for each doctor", ["Doctor settings are saved to the doctor's name in the cloud whenever they change, so they follow the doctor to any computer or browser. You can also set them all at once: pick your name at Doctor Login on the Katahdin front page to open your doctor settings page, then tap **Save All Settings**. Chart notes don't use the templates and shortcuts yet; that comes in a later version."], kind="info")
callout("HIPAA Compliance Filter", [
    "No longer shown on the page; it still runs behind the scenes for the associate doctors. When it is on, names, birth dates, phone numbers, addresses, emails, and insurance and ID numbers are taken out of the transcript before the chart note is written. The note and the file names show the appointment time (for example \"09:15 Appointment\") instead of the patient's name.",
    "To use your practice's own patient ID instead, pick Internal Patient ID in the HIPAA Compliance Patient Identifier box at the top of the cue card and type the ID; the note then reads \"Patient ID 1234\". Tooth numbers, findings, drugs and doses, and REF and lot numbers stay in the note. A banner on the recorder shows when the filter is on. It starts off for the lead doctor and on for associate doctors. The audio recording itself is not changed.",
], kind="info")

# 2 Record
section("2", "Record", "Talk through the visit, cue by cue")
shot(NEW + "359-record.png", 300, 461, "The Recording box and the Cue Card Mode cue card for a Periodic Exam.")
steps([
    "Tap the round record button. The first time on each computer, allow the microphone.",
    "**Assistant:** ask the patient's OK to record and say \"patient consents to recording\". Then say \"patient name\" and the patient's first and last name, spelling hard names (for example, \"patient name Bill Smith\"), and \"assistant name\" with your first name.",
    "Work through the cue card out loud. Say tooth numbers, findings and treatment so they make it into the note. Say anesthetics with the carpule count and the drug, for example \"two carpules of Septocaine one to one hundred.\"",
    "Tap **Stop and Save** to finish. (The big button only pauses and resumes.) Keep the page open until it says **Saved to Drive**.",
])
h2("The cue card")
p("The cue card is the checklist that keeps each chart note clinically complete and legally sound. It prompts what the medical-legal record needs, such as diagnosis, risks, benefits, alternatives and consent. Legal cues always stay on. Assistant prompts are on the left, doctor prompts on the right, and \"Also cover\" lists the remaining compliance items. Items tick off as they are heard. Tap an item to mark it done; tap again for N/A. **Required** items count toward the \"required open\" number at the top. **List** opens a dropdown of ready-made choices (for example risks, benefits and next visit).")
table(["Feature", "How it works"], [
    ["Select DX", "Opens standard diagnoses for the visit's area (pulpal and periapical, periodontal and peri-implant, caries, TMD, sleep apnea and others). Tap one, add a tooth number if needed, and it goes into the chart note."],
    ["S/RP", "Say the quadrants and the number of teeth in each out loud; the card asks for them."],
    ["Customize Cue Settings", "Turn cues on or off, mark them required, reword them or add your own, for this visit only or saved for this doctor."],
    ["Print Cue Card", "A paper copy for chairside."],
    ["Add Cue Cards", "Visit covers more than one procedure? Add another cue card here and it merges into this one. Everything on the added cards goes into the same chart note."],
    ["Surgical cards", "Ask for the antibiotics (or \"standard antibiotics\") and the pharmacy the prescriptions were sent to. Implant cards show the doctor's standard drilling and insertion speed."],
    ["Follow-ups", "Say \"create action item\" and the task (for example, \"create action item order an impression coping for #30\"). It goes to Digital Sticky Notes. Each doctor's Action Words are listed in Doctor Preferences."],
    ["Pop-ups", "Pop-ups hold the page still behind them; close the pop-up to scroll again. The Appointment Type list doesn't: the page keeps scrolling while it is open, and the list leaves room below it."],
], widths=["26%", "74%"])
callout("At Stop, if required items are missing", ["A warning above the buttons says how many required items aren't covered yet. Tap **Resume** to keep recording and cover them. Or close each one: **Add** (type or dictate it; it's added to the transcript) or **N/A** (it goes in the Recording Addendum as \"Not applicable (marked by the clinician)\"), with Undo. **Save anyway** saves without them."], kind="warn")
h2("Hands-free voice commands")
p("So nobody has to touch the screen with gloves on, say the wake word \"Echo\" before the command. Ordinary conversation won't trigger them. They start when you tap record, in Chrome, and an orange Voice Commands Are On banner shows under the button. Tap **Hands-Free Commands** in the Recording box to see every command, including the doctor's own Action Words.")
table(["Say", "What happens"], [
    ["\"Echo pause\"", "Pauses the recording."],
    ["\"Echo resume\"", "Keeps recording."],
    ["\"Echo stop and save\"", "Stops and saves the recording."],
], widths=["38%", "62%"], headbg=DGREEN)
h2("Pause and resume")
p("Tap the big button for a break: it shows two bars while recording and a circle while paused. Tap the circle to keep recording; the timer stops while paused. Stop and Save is the only way to stop. Everything goes into one recording.")
callout("Phones and tablets: keep the screen on", [
    "Keep the page open and the screen unlocked from the moment you tap record until it says Saved. Locking the phone or switching apps can stop a recording. The page keeps the screen on by itself while it records and saves. For long visits, a computer on steady Wi-Fi is the most reliable recorder.",
    "If a recording ever fails to reach Google Drive, it stays on the device and the Recording box shows **\"A recording hasn't reached Google Drive yet\"** with **Try Drive Again** and **Save a Copy**.",
], kind="warn")
h2("After Stop")
table(["Screen", "What to do"], [
    ["Tie Up Loose Ends: Reminder Setup", "If Digital Sticky Note is on, this box opens while your note writes itself. Tap the mic or type a reminder, pick the date (click anywhere in the date box) and how often it repeats, tick any staff who should also get it, and tap Save Sticky Note, or No Thanks. The doctor always gets it. Only the ✕ or No Thanks closes it. Anything clinical still belongs in the chart note."],
    ["Creating your chart note…", "Shows three steps: Saving recording to Drive, Creating transcript, Creating chart note. Tap **Start New Patient** to set up the next visit right away; the last patient keeps processing and shows up in Results. **Show Cue Card** goes back to the card."],
    ["Reset Patient", "Beside Pause, under the timer, for a bad start. During a recording it asks \"Discard this recording and start over?\" and, if you confirm, deletes that audio without sending it to Drive. Before or after a recording it just clears the screen; anything already saved keeps processing."],
], widths=["30%", "70%"])
h2("Other Ways to Upload (side menu)")
table(["Option", "How it works"], [
    ["Upload a File Instead", "**Upload a Recording** or **Upload a Transcript** opens the doctor's Recordings folder in Google Drive. Drop the file in; the transcript and chart note follow on their own."],
    ["Record with an iPhone Shortcut", "iPhone Shortcut Setup puts a Katahdin button on your iPhone Home Screen. One tap opens this page in Chrome with your doctor already picked, and you record just like on the computer. Ways to Record (PDF), under the Microphone setting, covers computer and mic options and iPhone tips."],
], widths=["30%", "70%"])

# 3 Results
section("3", "Results (Output)", "Legal-friendly chart note ready in minutes")
shot(NEW + "354-results.png", 400, 169, "Results: the latest transcript and chart note.")
p("After a recording saves, **View Raw Transcript** and **View Final Chart Note** fill like progress bars while the transcript and then the chart note are made, usually in 2 to 5 minutes. When a button is ready, tap it to open a pop-up.")
h2("Reviewing the chart note")
shot("04-chart-note.png", 360, 228, "The Final Chart Note pop-up (fictitious patient).")
steps([
    "Fix anything by typing, or tap **Edit by Voice**, say the change (for example, \"change the chief complaint to cold sensitivity on number 14\"), and tap again when you're done talking. Only that part is rewritten. **Undo** puts it back.",
    "**Add CDT Codes** suggests CDT codes from the note. Check every code.",
    "Tap **Copy Note for PMS** and paste it into the patient's chart in your PMS.",
    "Edits on the page are for copying into your PMS. They don't change the chart note saved in Google Drive. **Open in Drive** opens the saved note.",
])
h2("Also in the chart note pop-up")
table(["Button", "What it does"], [
    ["Patient Summary", "A plain-language summary of the visit for the patient. Choose the patient's Dental IQ (1 Simple to 5 Advanced) and Personality (Driver, Analytical, Amiable, Expressive), then **Print**, **Copy**, **Redraft** or **Email to Patient**. Check it before giving it to the patient."],
    ["Insurance Narrative", "A short claim narrative from the note and CDT codes, for crowns, build-ups, S/RP and similar. Tap Add CDT Codes first. Check every statement and code."],
], widths=["26%", "74%"])
h2("Below the two result buttons")
table(["Item", "What it does"], [
    ["Create Letter of Medical Necessity", "Acadia visits: drafted from the note. Fill in the bracketed items, check every statement before signing, then **Copy Letter** or **Save to Drive**."],
    ["Email Summary to Patient", ["Turn it on, enter the patient's email, then **Create Summary**, **View Summary** and **Email Summary**. Email only patients who gave verbal and written consent to receive email from this practice.", "It is sent from your Gmail: the button reads **Sending…**, then \"Sent to\" the address with the time. If it can't send, it says why and offers **Try Again**; the address you typed stays. **Send history** lists the last three sends. If \"email patient summary\" was said during the visit, this box turns light yellow as a reminder.", "On a computer, **Open in Gmail** opens the email filled in, ready for you to check and send. On a phone, use **Open Gmail App**. Other ways: **Outlook on the Web** or **Copy Email**."]],
    ["Sticky Notes from the Operatory", "Every loose end for this doctor, with the patient, date and visit. Tap **Show**, **Open Dental Sticky Notes**, or open it from Chart Tools, Digital Sticky Note Vault. The list shows only while its pop-up is open, so the next patient doesn't see it. Add one by typing or with the mic, tap **Done** when it's finished. Done and Archived lists keep the history (archived notes are kept 30 days)."],
    ["Echo Document List", "Every recent visit for this doctor with links to the audio, transcript, chart note, Sticky Notes and Patient Summary. Choose a time range. **Remove** only hides a row; the files stay in Google Drive. Open it from Chart Tools, Echo Document List (the archive). The list shows only while its pop-up is open."],
    ["Clear", "Tap when you're done so the next patient doesn't see the last one. The boxes also clear when the next recording starts."],
], widths=["30%", "70%"])
callout("Where everything is saved", ["Each recording, transcript and chart note is filed into the doctor's **Recordings**, **Transcripts** and **Chart Notes** folders in Google Drive, by date, named \"Patient - Appointment Type - date\". If no patient name was said, the name starts with the time and \"Unnamed Patient\"."], kind="good")

# Chart Tools
section("+", "Chart Tools", "Every tool, one tap away (side menu)", color=TEAL)
shot(NEW + "357-chart-tools.png", 300, 323, "Chart Tools.")
p("Tap Chart Tools in the side menu to see every tool as a card: Ryver, Digital Sticky Note Vault, Echo Document List, PIE Sheets for Patients, Perio Chart by Voice, Add to an Earlier Note, Dental Auxiliaries and the Dental Analogies Guide. Each opens in its own pop-up over the recorder.")

def perio():
    shot(NEW + "354-perio.png", 400, 250, "Perio Chart by Voice.")
    steps([
        "Enter the patient and the **Missing teeth** (type or use the mic).",
        "Tap **Start Charting** and call depths in order, three per tooth: upper facial #1 to #16, upper lingual #16 to #1, lower facial #32 to #17, lower lingual #17 to #32. Missing teeth are skipped.",
        "Say \"bleeding\" or \"plaque\" for the last site, \"recession 2 1 1\" for the side just charted, \"mobility 2\", \"tooth 14\" to jump, \"missing\" to mark the current tooth missing, and \"back\" to undo. You can also type depths.",
        "The chart saves automatically. **Copy to PMS** copies it as text, **Copy as Picture** as an image, **Save to Drive** saves it to the doctor's Perio Charts folder. **Next Patient** starts a new chart.",
    ])
card("Perio Chart by Voice", "Chart Tool", perio, edge=DGREEN)

def sherpa():
    shot(NEW + "358-ryver.png", 400, 117, "Ryver home: The Treatment Planning Climb, seven base camps.")
    p("Ryver turns an exam into a patient-ready Diagnostic and Treatment Strategy Report with a phased treatment plan. It opens with The Treatment Planning Climb: seven base camps, from the patient presenting with problems, through the diagnostic report, treatment plan presentation, the patient selecting a strategy, the doctor's final detailed plan and the patient accepting, to treatment starting. Every strategy lists its risks, benefits and alternatives, so the informed-consent conversation is documented, not just spoken.")
    steps([
        "**New Patient Case:** build the Problem List by typing or pasting, tapping teeth on the odontogram (or reading a photo or screenshot of it), speaking, uploading a file, or ticking Problem List Cues. **Organize the Problem List** sorts it and fills Case Details. **Load example** fills a fictitious sample case.",
        "**Case Details:** chief complaint, medical information, patient desires and goals, and doctor's considerations (never shown to the patient).",
        "**Diagnostic Directives (required):** Perio Diagnosis, Biomechanical Stress and Caries Risk. On Perio Diagnosis you can upload a picture of the perio chart.",
        "**Doctor Directives:** strategy level, number of strategies, a \"Do nothing / monitor\" row, pros and cons, phasing, dental influencer, financials, treatment area, the patient's financial ability and the doctor's clinical experience. They start from your Doctor Settings; change only what this case needs.",
        "**Patient Letter Directives:** patient dental IQ, Diagnostic Summary color bars, and tone.",
        "Tap **Build Diagnostic and Treatment Strategy Report**. Click any text to edit it.",
        "**Deliver:** export a PDF, Word file or Google Doc, **Print packet**, **Email to patient**, **Phone-friendly PDF** or **Consult presentation (PowerPoint)**. Check **PIE Sheets** to bundle them after the report.",
        "When the patient chooses a strategy, switch the mode to **Doctor-facing detailed summary** and tap Build Detailed Summary. After you've discussed it, tick Strategy discussed with the patient and tap Build Final Treatment Plan: every visit with its CDT codes, fees and timing, the consents to sign before treatment, and signature lines. Material selection in Ryver saves the doctor's own material defaults.",
    ])
    p("Also on the Ryver bar: **Resume case**, **Branding** (each dentist's name, logo and colors on letters and presentations), **Treatment Planning Auxiliaries** and **Upload Fee Schedule** (your own fees as a CSV: CDT code, description, fee; no patient information) and **Doctor Settings**. **Return to Main Screen** goes back.")
    h2("Doctor Settings")
    shot(NEW + "358-ryver-settings.png", 300, 282, "Doctor Settings on the Ryver bar: your default directives for new cases.")
    p("**Doctor Settings** holds your defaults for every new case: Default directives for new cases (with **Reset to Katahdin defaults**), Where the recommended strategy goes, Exams included at each level, Advanced training, AGD standing, Clinical competency, Temporary teeth you offer, Material selection and Trailfinder Referrals. Changes save as you tap, and you can still change any directive on a single case.")
    callout("Why second to last?", [["The recommended strategy sits second to last by default because of the decoy effect (Dan Ariely, Predictably Irrational): the most complete strategy beside it makes the recommendation feel balanced rather than extreme. Change the position in Doctor Settings."]], kind="sherpa")
card("Ryver Dental Treatment Planning (Diagnostic and Treatment Strategy Report)", "Dental treatment planning, powered by Dental Sherpa", sherpa, edge="#7b4fc0")

table(["Tool", "What it does"], [
    ["Add to an Earlier Note", "Find a past chart note (**Find Notes**, **Search Google Drive** or **Go to Google Drive**), tap **Dictate** to add an addendum without retyping, then **Save Addendum** or **Copy Addendum**. Uses the doctor picked at the top of the page."],
    ["PIE Sheets for Patients", "Pre-op, post-op and PIE sheets by procedure, on each practice's letterhead. Print or save as PDF."],
    ["Dental Auxiliaries", "PIE Sheets (Patient Information Essays), the Dental Analogies guide, consents and refusals, treatment planning guides and medical clearance forms. Files open in Google Drive to print, download or share."],
], widths=["28%", "72%"])

# References
section("R", "References", "Your Records by Date (side menu)", color=TEAL)
shot(NEW + "357-records.png", 360, 203, "References: Your Records by Date.")
p("Open References in the side menu for Your Records by Date, this User Guide and the Dental Analogies Guide. Pick your doctor first. Pick a tab (Recordings, Transcripts, Chart Notes, Perio Charts, Sticky Notes, Ryver Treatment Plans), a date or All Dates, and optionally a patient name. Each date opens to that day's appointments by time (\"Unnamed Patient\" if no name was said). Transcripts and chart notes open right on the page. Nothing to do here; everything files itself.")
table(["Behind the scenes", "What it means for you"], [
    ["Dental vocabulary", "Transcription listens for a list of dental and prosthodontic terms, and the note writer and voice editor use the same list to correct misheard words (for example \"sep to cane\" becomes Septocaine)."],
    ["Speakers and languages", "The transcript labels who is speaking (doctor, assistant, patient), so the note can tell what the patient reported from what the doctor found, and small talk is left out. Visits in Spanish, or mixing Spanish and English, are transcribed; the chart note is always written in English."],
], widths=["28%", "72%"])

# Good habits
section("✓", "Good Habits and Privacy", "Every visit, every patient", color=DGREEN)
callout("Every visit", [[
    "Every patient signs the Katahdin HIPAA consent before recording.",
    "First initial and last name only for the patient.",
    "Review every note before it goes into your PMS. The AI can mishear or leave items as \"Not stated.\"",
    "Check every AI draft (Patient Summary, Insurance Narrative, Letter of Medical Necessity, CDT codes, Ryver report) before it reaches a patient, a claim or a signature.",
    "Email patients only with their verbal and written consent.",
    "Tap Clear or Reset Patient before the next patient.",
]], kind="good")

# Coming later
section("→", "Coming Later", "Not built yet", color=ORANGE, newpage=False)
table(["Coming", "What it will do"], [
    ["Direct link to your PMS", "Send the finished note straight into the PMS instead of copy and paste."],
    ["Shared iPhone Shortcut link", "Add the Katahdin shortcut with one tap instead of building it."],
    ["Referrals for Acadia visits", "Referral letters built from the visit."],
    ["Skip Silence", "Pauses during long quiet stretches using speech detection, so drills and suction don't count as talking and first words aren't cut off."],
    ["Prosthodontic glossary", "The full Glossary of Prosthodontic Terms in the vocabulary."],
    ["Secure doctor login and the Katahdin iPhone app", "Username and password login is built in and turns on once the first doctor login is created; it then replaces the doctor list."],
], widths=["32%", "68%"], headbg=ORANGE)
w('</body></html>')

open(sys.argv[1], "w", encoding="utf-8").write("\n".join(out))
