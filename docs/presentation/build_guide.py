"""FedCAST explained simply: one combined PDF (reuses the synopsis styles)."""
SRC = "/tmp/claude-0/-home-user-playra/4ff7dc0a-bb0c-5b95-a9aa-2dbbccce92c9/scratchpad/synopsis/build.py"
src = open(SRC).read()
exec(src[:src.index("S = []")].replace("Project Synopsis · Stream Processing Analytics", "FedCAST explained simply"))

SH = "/tmp/claude-0/-home-user-playra/4ff7dc0a-bb0c-5b95-a9aa-2dbbccce92c9/scratchpad/shots/"
SL = "/tmp/claude-0/-home-user-playra/4ff7dc0a-bb0c-5b95-a9aa-2dbbccce92c9/scratchpad/deck/hi-"
code = ParagraphStyle("code", parent=body, fontName="Courier", fontSize=9.5, leading=13, alignment=0,
                      backColor=colors.HexColor("#F1F3F6"), borderPadding=6, spaceBefore=4, spaceAfter=10)
qa = ParagraphStyle("qa", parent=body, spaceAfter=3)
S = []

def C(t):  # code block
    S.append(Paragraph(t.replace("\n", "<br/>"), code))

# ------------------------------------------------------------------ cover
S += [Spacer(1, 1.4 * cm),
      P("THE COMPLETE GUIDE", ParagraphStyle("k", fontName="Sans-B", fontSize=10, textColor=colors.HexColor("#5B7899"), alignment=TA_CENTER)),
      Spacer(1, 6),
      P("FedCAST Explained Simply", ParagraphStyle("t", fontName="Sans-B", fontSize=26, leading=32, alignment=TA_CENTER, textColor=ACCENT)),
      Spacer(1, 6),
      P("What the project is, how it works, how to read every graph and demo, how to run it, and how to present it to professors",
        ParagraphStyle("s", parent=body, alignment=TA_CENTER, fontSize=12, leading=16, textColor=colors.HexColor("#444444"))),
      Spacer(1, 18)]
S.append(callout(
    "<b>The whole project in one sentence.</b> Many devices each collect their own data. We want one shared "
    "summary of everything, but sending data costs money, so each device must send only the most useful bits. "
    "Our method, <b>FedCAST</b>, works out exactly how useful each bit is and sends the most useful ones, using "
    "<b>Apache Kafka</b> to deliver them reliably."))
S.append(Spacer(1, 12))
S.append(P("How to use this guide", h2))
S.append(table([
    ["Part", "What you get"],
    ["1. The words you need", "Every technical word, in plain language"],
    ["2. The story", "A building with 10 sensors, step by step"],
    ["3. The big idea", "Update A vs update B: the heart of the project"],
    ["4. How FedCAST works", "The four steps each device runs, and why Kafka"],
    ["5. How we tested it", "What \"cost ratio\" means and what we compared against"],
    ["6. Reading the graphs", "Every chart in the dashboard and the slides, explained"],
    ["7. The demos", "The slider demo and the live Kafka demo"],
    ["8. Versions v1 to v4", "Why there are several versions and which one counts"],
    ["9. Running it on your laptop", "Windows commands, step by step"],
    ["10. Presenting to professors", "A 5-minute script and answers to likely questions"],
], [5.2 * cm, 11.2 * cm]))

# ------------------------------------------------------------------ 1 glossary
S.append(PageBreak())
S.append(P("1. The words you need", h1))
S.append(P("Learn these first. Everything else uses them."))
S.append(table([
    ["Word", "Simple meaning", "In our example"],
    ["Data stream", "Data that never stops arriving", "A sensor reading every second"],
    ["Edge device", "A small device that collects data", "One temperature sensor"],
    ["Cluster", "A group of similar readings", "\"Rooms around 22°C\""],
    ["Clustering", "Finding those groups automatically", "Finding 22°C, 26°C and 30°C groups"],
    ["Coordinator", "The central computer that combines everyone's summaries", "The building's main server"],
    ["Federated", "Devices keep raw data and send only summaries", "Sensors send summaries, not every reading"],
    ["Byte budget", "How much each device may send, like a data plan", "10 bytes per second per sensor"],
    ["Drift", "The data changes over time", "The air conditioning breaks; a 35°C group appears"],
    ["Non-IID", "Each device sees different data", "The server-room sensor never sees 22°C"],
    ["Apache Kafka", "Reliable message \"post office\" software", "Carries updates from sensors to the coordinator"],
    ["Top-k", "The usual method: send the biggest changes", "Our main competitor"],
    ["FedCAST", "Our method: send the most useful changes", "What we built"],
    ["Cost ratio", "Error compared with a perfect server (1.0 = perfect)", "1.10 means 10% worse than perfect"],
], [3.2 * cm, 6.8 * cm, 6.4 * cm]))

# ------------------------------------------------------------------ 2 story
S.append(P("2. The story", h1))
S.append(P("A building has <b>10 temperature sensors</b>. The manager wants one live picture of the building:"))
S.append(bullets(["Most rooms are about 22°C.", "The server room is about 30°C.", "The kitchen is about 26°C."]))
S.append(P("These three groups are the <b>clusters</b>. Here is what happens every second:"))
S.append(numbered([
    "<b>Each sensor keeps a small summary.</b> It cannot send every reading, because the network is slow and costs money.",
    "<b>Each sensor sends a few updates</b> about its summary to the coordinator, staying within its byte budget.",
    "<b>The coordinator combines all updates</b> into one shared picture and sends it back to every sensor.",
]))
S.append(callout("<b>The problem.</b> A sensor is allowed only a few bytes. It has many possible updates. "
                 "<b>Which ones should it send?</b> That single question is what the whole project answers."))
S.append(P("Three things make it hard at the same time:", body))
S.append(bullets([
    "<b>Every sensor is different.</b> Each sees only part of the building.",
    "<b>The data changes.</b> New hot spots appear, old patterns fade.",
    "<b>Bytes are limited.</b> Every byte costs money or battery.",
]))

# ------------------------------------------------------------------ 3 big idea
S.append(PageBreak())
S.append(P("3. The big idea: update A vs update B", h1))
S.append(P("A sensor has room in its budget for <b>one</b> update. It has two choices:"))
S.append(table([
    ["", "Update A", "Update B"],
    ["What it says", "200 more readings at 22°C", "6 readings at 35°C"],
    ["How big a change", "Big", "Tiny"],
    ["Does the coordinator already know it?", "Yes: rooms are about 22°C", "No: a brand-new hot spot"],
    ["How useful", "Useless", "Very useful"],
], [5.4 * cm, 5.5 * cm, 5.5 * cm]))
S.append(Spacer(1, 8))
S.append(bullets([
    "The usual method, <b>top-k</b>, sends the <b>biggest change</b>. It sends A, and the bytes are wasted.",
    "<b>FedCAST</b> calculates exactly how much each update would <b>improve the shared picture</b>. It sends B.",
]))
S.append(fig(SL + "05.jpg", 14.5, "The key-idea slide from your presentation (slide 5). Grey bars: how big each change is. Red bars: how useful it really is."))
S.append(callout("<b>The formula, in words.</b> The value of an update is how far it would move the coordinator's "
                 "group centre, squared, divided by the size of the group. Update A lands exactly on the centre, so it "
                 "moves nothing and is worth <b>zero</b>, however many readings it contains. Update B is far away, "
                 "so it is worth a lot."))

# ------------------------------------------------------------------ 4 how it works
S.append(PageBreak())
S.append(P("4. How FedCAST works", h1))
S.append(P("Every second, each device runs four steps:"))
S.append(table([
    ["Step", "What happens", "Simple version"],
    ["1. Summarize", "Group readings into a few small summaries (micro-clusters)", "Keep a short notebook, not every reading"],
    ["2. Value each update", "Compute the exact value of each possible update", "Ask: how much would this help the boss?"],
    ["3. Pick within budget", "Pick the most valuable update, re-check the rest, pick the next; never send a harmful one", "Spend the data plan on what matters"],
    ["4. Send small", "Compress each update to 8-bit numbers (about 4× smaller) and send it over Kafka", "Pack it tightly and post it"],
], [3.4 * cm, 7.2 * cm, 5.8 * cm]))
S.append(P("The budget is never broken", h2))
S.append(P("Each device has a \"token bucket\", like a prepaid data balance that refills a few bytes every second. "
           "A device can only send what its bucket holds. If the bucket is about to overflow (bytes that would be "
           "wasted anyway), it sends something useful instead of nothing."))
S.append(P("Why Apache Kafka?", h2))
S.append(P("Kafka is the post office between the devices and the coordinator. It does real work, not just delivery:"))
S.append(table([
    ["Kafka feature", "What it gives us"],
    ["Messages keyed by device", "Each device's updates stay in the right order"],
    ["Idempotent producers + sequence numbers", "A repeated message is never counted twice (exactly once)"],
    ["Compacted changelog topic", "After a crash, the coordinator reloads its state and continues"],
    ["Compacted model topic", "Any device that reconnects gets the newest shared picture at once"],
], [6.0 * cm, 10.4 * cm]))
S.append(P("The whole system (Kafka, coordinator and devices) runs on one laptop in under 1 GB of RAM."))

# ------------------------------------------------------------------ 5 testing
S.append(P("5. How we tested it", h1))
S.append(P("We ran FedCAST and the other methods on the <b>same data</b> with the <b>same byte budget</b>, and measured "
           "the error of the shared picture."))
S.append(callout("<b>Cost ratio = error of our shared picture ÷ error of a perfect server that received every reading.</b><br/>"
                 "1.00 = perfect · 1.10 = 10% worse than perfect · <b>lower is better</b>."))
S.append(Spacer(1, 6))
S.append(table([
    ["Data", "What it is"],
    ["SynDrift", "Fake data where we know exactly when groups appear, move and vanish"],
    ["Intel Lab", "54 real sensors in a research lab (temperature, humidity, light)"],
    ["Gas Sensor Drift", "Real chemical sensors over 36 months"],
    ["CoverType", "Real forest data in its natural order"],
    ["NSL-KDD", "Real network traffic with attacks"],
    ["Shuttle, Pen-Digits, Letter", "Standard benchmark data sets"],
], [5.0 * cm, 11.4 * cm]))
S.append(P("We compared against: <b>top-k</b> (send the biggest changes, the strongest competitor), <b>Periodic-Δ</b> "
           "(send every few seconds) and <b>k-FED</b> (a one-shot federated clustering method). Every comparison was "
           "repeated with 5 random seeds and checked with statistical tests, so the results are not luck."))

# ------------------------------------------------------------------ 6 graphs
S.append(PageBreak())
S.append(P("6. How to read every graph", h1))
S.append(P("Graph 1: cost ratio vs bytes sent (the main dashboard chart)", h2))
S.append(fig(SH + "main_chart.png", 16, "SynDrift, the main dashboard chart."))
S.append(bullets([
    "<b>Left to right:</b> more bytes sent (more expensive).",
    "<b>Bottom to top:</b> more error (worse).",
    "<b>The best place is the bottom-left:</b> little error with few bytes.",
    "The dashed line at <b>1.0</b> is \"perfect\".",
    "The <b>blue line (FedCAST)</b> hugs the bottom: almost perfect even with few bytes. The orange line (top-k) needs more bytes to get there; green and yellow (Periodic-Δ, k-FED) stay much higher.",
]))
S.append(P("Graph 2: head-to-head wins", h2))
S.append(fig(SL + "12.jpg", 13.5, "Slide 12: how often FedCAST won against top-k."))
S.append(bullets([
    "Each bar is the <b>share of fair contests FedCAST won</b> against top-k (same data, same budget, same seed).",
    "<b>50% would be a coin flip.</b> 82.5% means FedCAST wins about 4 times out of 5 when data changes.",
    "The grey <b>40%</b> bar is for data that does not change: a tie. When nothing changes, both methods pick the same updates.",
]))
S.append(P("Graph 3: picking updates", h2))
S.append(fig(SL + "11.jpg", 13.5, "Slide 11: how often each method picked the best possible updates."))
S.append(bullets([
    "We froze the devices at <b>10,311 real moments</b> and tried <b>every possible choice</b> to find the perfect one.",
    "Bars show how often each method made that perfect choice when sending 1, 2 or 4 updates.",
    "FedCAST-v4 (blue) is perfect almost every time. Top-k (orange) rarely is, and <b>19% of the time its choice made the picture worse</b>.",
]))
S.append(P("Graph 4: harder cases, attacks and Kafka", h2))
S.append(bullets([
    "<b>Harder cases (slide 13):</b> two bars per case, lower is better. With 256 numbers per reading, FedCAST gets 1.002 (almost perfect) while top-k gets 1.727 with the same bytes. With 100 devices FedCAST won all 40 contests.",
    "<b>Spotting attacks (slide 14):</b> F1 is a score from 0 to 1 for finding attacks (higher is better). FedCAST 0.90 vs top-k 0.79 at the smallest budget.",
    "<b>Kafka latency (slide 15):</b> left to right, number of devices; up and down, delay in milliseconds. FedCAST stays around 30–38 ms; sending raw data takes 112–140 ms.",
    "<b>Drift timeline (dashboard):</b> left to right is time; up is how correct the picture is (1.0 = perfect). Dotted lines mark when a new group appears. FedCAST recovers quickly after each change while sending fewer bytes.",
]))

# ------------------------------------------------------------------ 7 demos
S.append(PageBreak())
S.append(P("7. The demos", h1))
S.append(P("Demo 1: the slider explainer (top of the dashboard)", h2))
S.append(fig(SH + "demo_crop.png", 10.5, "The explainer at the top of the dashboard."))
S.append(bullets([
    "The <b>grey dots</b> are what the coordinator already knows; the <b>cross</b> is its group centre.",
    "The <b>black dots (A)</b> are many new readings landing right on the centre.",
    "The <b>orange dots (B)</b> are a few new readings far away.",
    "Black bars: <b>size of change</b>. A is huge, B is small.",
    "Orange bars: <b>exact value</b>. A is zero, B is high.",
    "The two boxes at the bottom say what each method sends: <b>top-k sends A</b> (removes 0% of the error), <b>FedCAST sends B</b> (removes all of it).",
    "Move the sliders: more points in A, or B further away. Top-k keeps choosing the big, useless update.",
]))
S.append(P("Demo 2: the live Kafka run", h2))
S.append(P("It starts a real Kafka server, a coordinator and 10 pretend sensors streaming data. At the end it prints "
           "the accuracy (ARI: 1.0 = perfect agreement) and the bytes sent. It shows the real system works, not just "
           "the theory. Commands are in Part 9."))

# ------------------------------------------------------------------ 8 versions
S.append(PageBreak())
S.append(P("8. Versions v1 to v4", h1))
S.append(P("Like app updates, we improved FedCAST step by step. <b>v4 is the final version</b>; it is what the paper, "
           "dashboard and slides present. v3 appears in some charts only to show the improvement."))
S.append(table([
    ["Version", "What it does", "Wins vs top-k"],
    ["v1", "Ranks updates by a rough estimate of usefulness", "62%"],
    ["v2", "Uses the exact value formula", "64–75%"],
    ["v3", "v2 + use spare bytes that would expire + break ties by size", "72%"],
    ["v4 (final)", "Picks updates one at a time, re-checks after each pick, never sends a harmful update", "82.5%"],
], [2.6 * cm, 10.2 * cm, 3.6 * cm]))
S.append(P("Why v4 was needed: two updates can cancel each other out (\"+5°C\" and \"−5°C\" for the same group). "
           "Sending just one of them makes the picture worse. v3 judged each update alone and occasionally did that; "
           "v4 judges them together and never does."))

# ------------------------------------------------------------------ 9 running
S.append(P("9. Running it on your laptop (Windows)", h1))
S.append(P("Install once: Git, Python 3.11 (tick \"Add Python to PATH\"), VS Code with the Python extension. "
           "Docker Desktop only if you want the live Kafka demo."))
S.append(P("Get the code and set it up (VS Code terminal, PowerShell):", body))
C("git clone -b v4/optimality-and-dashboard https://github.com/kushsriv/SPA.git\ncd SPA\npython -m venv .venv\n"
  ".venv\\Scripts\\Activate.ps1\npython -m pip install --upgrade pip\npip install -e . pytest")
S.append(P("Wait for <i>Successfully installed ...</i> before typing anything. Then:", body))
C("python -m pytest -q          # should print: 24 passed\nfedcast dashboard            # open http://localhost:8000 (Ctrl+C to stop)")
S.append(P("One simulated experiment (no Kafka needed; data downloads the first time):", body))
C("fedcast sim --dataset syndrift --method fedcast --param 10 --rank v4 --quant --overflow")
S.append(P("Live Kafka demo (Docker Desktop must be running, about 1 GB of free RAM):", body))
C("docker compose -f docker/docker-compose.yml up -d\n"
  "fedcast demo --dataset syndrift --method fedcast --param 10 --rank v4 --quant --overflow --duration 300 --speed 10\n"
  "docker compose -f docker/docker-compose.yml down")
S.append(table([
    ["If you see", "Do this"],
    ["Operation cancelled by user", "Run the pip install again and wait for it to finish"],
    ["Activate.ps1 cannot be loaded", "Run once: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned"],
    ["No module named 'resource'", "Run git pull: this Windows bug is fixed on the branch"],
    ["Dashboard says it cannot load data", "Run git pull, then fedcast dashboard again"],
], [6.0 * cm, 10.4 * cm]))
S.append(P("Do not run the full experiment suite (experiments/run.py) on a laptop: it is thousands of runs. All results "
           "are already saved, so the dashboard and paper work without it.", body))

# ------------------------------------------------------------------ 10 presenting
S.append(PageBreak())
S.append(P("10. Presenting to professors", h1))
S.append(P("A 5-minute script", h2))
S.append(table([
    ["Time", "What to say", "Slide"],
    ["0:30", "\"Many edge devices share one clustering model over limited networks. Each can send only a few bytes. The question is <b>what</b> to send.\"", "2–4"],
    ["0:30", "\"Existing systems send on a timer, or send the biggest change. That is top-k, the standard in federated learning.\"", "4, 6"],
    ["1:00", "\"The biggest change isn't the most useful one.\" Explain A vs B. \"We derived an exact formula for how much an update improves the server's clustering, so devices send by value, not size.\"", "5"],
    ["1:00", "\"Each device values its updates, picks the best within its budget, compresses them and sends them over Kafka, which keeps them in order, delivers them exactly once and recovers from crashes.\"", "8, 9"],
    ["1:30", "\"On changing data FedCAST beats top-k in 82.5% of fair comparisons. It picks the best possible updates 96–100% of the time; top-k makes things worse 19% of the time. A crash recovered in 1.1 seconds; a 22-second Kafka outage lost 0 of 758 messages.\"", "11–16"],
    ["0:30", "\"When data doesn't change it's a tie, and k-FED uses fewer bytes at the very smallest budgets. We report both.\"", "17"],
], [1.4 * cm, 13.2 * cm, 1.8 * cm]))
S.append(P("Questions professors will likely ask", h2))
for q, a in [
    ("What is new here? Isn't this just top-k?", "No. Top-k ranks by the size of a change. We rank by the exact improvement to the clustering, and we prove that size can be arbitrarily misleading."),
    ("Why Kafka and not plain sockets?", "Kafka gives ordering, exactly-once delivery, crash recovery and the latest model for free. Without it we would have to write all of that ourselves."),
    ("Is the win real or luck?", "Every comparison is repeated with 5 seeds and tested statistically (Wilcoxon). The chance that 82.5% wins is luck is about 1 in 10<super>18</super>."),
    ("Where does it fail?", "On unchanging data it is a tie, and at the very smallest budgets k-FED uses fewer bytes. Over all budgets together, the ranking test cannot separate FedCAST from top-k; the significant wins come from the paired tests."),
    ("What are v3 and v4?", "Our earlier and final versions. v4 picks updates one at a time and never sends a harmful one."),
    ("Does it run on real hardware?", "Yes: a real Kafka broker, and 10 devices each in its own container with real network limits. Not yet on physical sensors over real Wi-Fi; that is future work."),
    ("What about privacy?", "Devices send summaries, not raw data, but we do not add formal privacy (differential privacy). That is future work."),
]:
    S.append(P(f"<b>Q: {q}</b><br/>A: {a}", qa))
S.append(Spacer(1, 8))
S.append(callout("<b>The one sentence to remember:</b> each device sends the update that helps the shared model most, "
                 "not the one that changed most. If you can draw update A and update B on a whiteboard, you can "
                 "answer almost any question about the project."))

out = "/home/user/spa/docs/FedCAST_Explained_Simply.pdf"
doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=2.3 * cm, rightMargin=2.3 * cm, topMargin=2.0 * cm,
                        bottomMargin=2.0 * cm, title="FedCAST Explained Simply", author="FedCAST team",
                        subject="Complete simple guide to the FedCAST project")
doc.build(S, onFirstPage=on_page, onLaterPages=on_page)
print("ok", out)
