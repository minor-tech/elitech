"""Source of truth for the step-explainer series (salon, dental, real estate, designer sellers).

Writes src/steps/data/<id>.json, read by both the voice script (scripts/steps_voices.py) and Remotion (src/steps).
Per line: narration text, on-screen headline (*word* = lime highlight), caption highlight words, stickers
[label, icon, side 0=left/1=right], and what the phone shows. Item "at" is seconds from the line's start
(negative = seconds before the line's end). Run: python3 scripts/steps_data.py
"""
import json
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / 'src/steps/data'

S = {}
S['salon'] = {
    "id": "salon", "business": "Glow Studio", "avatar": "scissors", "cta": "SALON", "ctaTitle": "Want this for *your salon?*",
    "kinds": [["Hair", "scissors"], ["Nails", "polish"], ["Barber", "comb"]],
    "lines": [
        {"id": "hook", "text": "How salons fill their chairs on WhatsApp with an AI agent. Hair, nails, braids, barbers.", "headline": "How Salons Fill Their *Chairs* on *WhatsApp*", "hl": ["chairs", "whatsapp", "agent"], "items": []},
        {"id": "s1", "step": 1, "text": "It's eleven PM. A client wants braids for Saturday. She sends one word. Hi.", "headline": "Client says *“Hi”*", "hl": ["eleven", "braids", "hi"],
         "stickers": [["Even at midnight", "moon", 0]], "items": [{"t": "out", "text": "Hi", "at": -1.0}]},
        {"id": "s2", "step": 2, "text": "In seconds, she gets a welcome and three buttons. Book, see prices, or talk to the salon.", "headline": "Welcome + *3 buttons*", "hl": ["seconds", "three", "book"],
         "stickers": [["Replies in seconds", "bolt", 1]], "items": [{"t": "typing", "at": 0, "until": 0.7}, {"t": "in", "text": "Welcome to **Glow Studio** ✨\nHow can we help you today?", "at": 0.7}, {"t": "buttons", "labels": ["Book an appointment", "Prices", "Talk to the salon"], "at": 1.2, "pick": 0, "pickAt": -0.5}]},
        {"id": "s3", "step": 3, "text": "She taps book. Every style, with the time it takes and the price.", "headline": "Every *style* listed", "hl": ["book", "style", "price"],
         "stickers": [["Prices upfront", "tag", 1]], "items": [{"t": "sheet", "title": "Choose a style", "at": 0.5, "rows": [["Knotless braids", "4 hrs", "KSh 4,500"], ["Silk press", "2 hrs", "KSh 2,500"], ["Gel nails", "1 hr", "KSh 1,500"], ["Haircut + beard", "45 min", "KSh 800"], ["Colour", "3 hrs", "KSh 5,000"]], "pick": 0, "pickAt": -0.6}]},
        {"id": "s4", "step": 4, "text": "She picks knotless braids, then her favourite stylist.", "headline": "Pick the *stylist*", "hl": ["knotless", "stylist"],
         "stickers": [["Photos of their work", "photo", 0]], "items": [{"t": "sheet", "title": "Choose a stylist", "at": 0.2, "rows": [["Wanjiku", "Braids · 4.9 ★", ""], ["Akinyi", "Colour · 4.8 ★", ""], ["Otieno", "Barber · 4.9 ★", ""]], "avatars": True, "pick": 0, "pickAt": -0.7}]},
        {"id": "s5", "step": 5, "text": "Saturday. Only the free slots show. Ten AM.", "headline": "Only *free* slots", "hl": ["saturday", "free", "ten"],
         "stickers": [["No double booking", "calendar", 1]], "items": [{"t": "slots", "at": 0.2, "days": ["Thu 12", "Fri 13", "Sat 14", "Sun 15"], "day": 2, "times": ["8:00 AM", "10:00 AM", "1:00 PM", "3:30 PM"], "taken": [0, 3], "pick": 1, "pickAt": -0.8}]},
        {"id": "s6", "step": 6, "text": "The AI asks one thing. Hair length? Shoulder length. Noted for the stylist.", "headline": "One smart *question*", "hl": ["one", "length", "noted"],
         "stickers": [["Stylist comes prepared", "check", 0]], "items": [{"t": "out", "text": "Knotless braids · Wanjiku\nSat 14 · 10:00 AM", "at": 0}, {"t": "in", "text": "One quick question: how long is your hair now?", "at": 0.6}, {"t": "out", "text": "Shoulder length", "at": 2.2}, {"t": "in", "text": "Noted for Wanjiku ✔", "at": -0.9}]},
        {"id": "s7", "step": 7, "text": "A small deposit on M-Pesa holds the chair.", "headline": "*M-Pesa* deposit holds it", "hl": ["deposit", "m-pesa", "chair"],
         "stickers": [["Fewer no-shows", "shield", 1]], "items": [{"t": "mpesa", "amount": "KSh 500", "at": 0.2, "paidAt": -0.6}]},
        {"id": "s8", "step": 8, "text": "Friday, the reminder goes out by itself. One to confirm, two to move it.", "headline": "Reminder *the day before*", "hl": ["reminder", "itself", "confirm"],
         "stickers": [["No calls needed", "bell", 0]], "items": [{"t": "in", "text": "⏰ Reminder: braids with Wanjiku tomorrow, 10:00 AM.\nReply 1 to confirm, 2 to reschedule.", "at": 0.4}, {"t": "out", "text": "1", "at": -1.0}]},
        {"id": "s9", "step": 9, "text": "After the visit, it asks for a review. Six weeks later: time for a touch up?", "headline": "Review + *rebook*", "hl": ["review", "six", "touch"],
         "stickers": [["Clients come back", "heart", 1]], "items": [{"t": "review", "at": 0.3}, {"t": "in", "text": "Hi Amina! It's been 6 weeks 💇‍♀️ Time for a touch-up?", "at": -2.0}]},
        {"id": "s10", "step": 10, "text": "Want a real person? One tap brings in your team.", "headline": "Want a person? *One tap.*", "hl": ["person", "one", "team"],
         "stickers": [["Your team takes over", "users", 0]], "items": [{"t": "handoff", "name": "Wanjiku", "at": 0.8}]},
        {"id": "cta", "cta": True, "text": "Comment SALON, and I'll set this up for your salon.", "hl": ["salon"], "items": []},
    ]}

S['dental'] = {
    "id": "dental", "business": "Sunny Smile Clinic", "avatar": "tooth", "cta": "SMILE", "ctaTitle": "Want this for *your clinic?*",
    "kinds": [["Dental", "tooth"], ["After hours", "moon"], ["Urgent care", "fire"]],
    "lines": [
        {"id": "hook", "text": "Your clinic is closed. The toothache isn't. Here's how an AI agent books it anyway.", "headline": "Your Clinic Is *Closed*. The Toothache Isn't.", "hl": ["closed", "toothache", "anyway"], "items": []},
        {"id": "s1", "step": 1, "text": "Ten PM. A patient writes: my tooth really hurts.", "headline": "Patient writes at *10 PM*", "hl": ["ten", "hurts"],
         "stickers": [["After hours", "moon", 0]], "items": [{"t": "out", "text": "Hi, my tooth really hurts 😣", "at": -1.4}]},
        {"id": "s2", "step": 2, "text": "The AI asks two quick questions. Swelling? Fever?", "headline": "AI checks *how bad*", "hl": ["two", "swelling", "fever"],
         "stickers": [["Triage in chat", "chat", 1]], "items": [{"t": "typing", "at": 0, "until": 0.6}, {"t": "in", "text": "Sorry to hear that. Two quick questions:\nAny swelling? Any fever?", "at": 0.6}, {"t": "buttons", "labels": ["Swelling", "Fever", "Neither"], "at": 1.0, "pick": 0, "pickAt": -0.4}]},
        {"id": "s3", "step": 3, "text": "Swelling, yes. It's flagged urgent, and offered the first slot tomorrow.", "headline": "Urgent? *Flagged*", "hl": ["swelling", "urgent", "first"],
         "stickers": [["Urgent first", "fire", 0]], "items": [{"t": "in", "text": "🔴 Marked urgent. First slot tomorrow:", "at": 1.0}, {"t": "buttons", "labels": ["Tue 8:30 AM", "Tue 9:15 AM", "Other times"], "at": 1.5}]},
        {"id": "s4", "step": 4, "text": "Eight thirty AM. Booked, without anyone at the desk.", "headline": "Booked for *8:30 AM*", "hl": ["eight", "booked", "desk"],
         "stickers": [["Booked in 1 minute", "check", 1]], "items": [{"t": "pickbtn", "at": 0.1}, {"t": "in", "text": "✅ You're booked: Tue 8:30 AM with Dr. Otieno.", "at": 1.2}]},
        {"id": "s5", "step": 5, "text": "New patient? Name, allergies, insurance. Filled right in the chat.", "headline": "New patient *form*", "hl": ["new", "allergies", "chat"],
         "stickers": [["No clipboard", "clipboard", 0]], "items": [{"t": "form", "at": 0.3, "fields": [["Name", "Brian Mwangi"], ["Allergies", "Penicillin"], ["Insurance", "SHA"]], "fillAt": [1.0, 2.0, 3.0]}]},
        {"id": "s6", "step": 6, "text": "It sends the location, and what to bring.", "headline": "Directions + *what to bring*", "hl": ["location", "bring"],
         "stickers": [["Map pin", "pin", 1]], "items": [{"t": "pin", "label": "Sunny Smile Clinic · Ngong Rd", "at": 0.3}, {"t": "in", "text": "Bring your ID and insurance card 🪪", "at": 1.3}]},
        {"id": "s7", "step": 7, "text": "At eight, the front desk opens the calendar. Urgent, in red, at the top.", "headline": "Front desk *sees it first*", "hl": ["eight", "calendar", "red"],
         "stickers": [["Calendar fills itself", "calendar", 0]], "panel": {"t": "dashboard", "title": "Front desk · Tuesday", "at": 0.6, "rows": [["8:30", "Brian M. · Toothache", "URGENT · SWELLING", True], ["9:15", "Faith K. · Cleaning", "", False], ["10:00", "John O. · Filling", "", False]], "newAt": 1.4}, "items": []},
        {"id": "s8", "step": 8, "text": "After treatment: aftercare tips, and a check in two days later.", "headline": "Aftercare + *check-in*", "hl": ["aftercare", "two"],
         "stickers": [["Patients feel cared for", "heart", 1]], "items": [{"t": "in", "text": "Aftercare tips:\n• No hot drinks for 2 hours\n• Rinse gently with salt water", "at": 0.3}, {"t": "in", "text": "Hi Brian, how's the tooth feeling today?", "at": -1.4}]},
        {"id": "s9", "step": 9, "text": "Six months later, it books the checkup.", "headline": "Books the *next checkup*", "hl": ["six", "checkup"],
         "stickers": [["Empty slots fill", "calendar", 0]], "items": [{"t": "in", "text": "It's been 6 months, Brian. Time for your checkup?", "at": 0.2}, {"t": "buttons", "labels": ["Book my checkup", "Later"], "at": 0.7, "pick": 0, "pickAt": -0.5}]},
        {"id": "s10", "step": 10, "text": "And any time, one tap brings in your team.", "headline": "Want a person? *One tap.*", "hl": ["one", "team"],
         "stickers": [["Your team takes over", "users", 1]], "items": [{"t": "handoff", "name": "Reception", "at": 0.6}]},
        {"id": "cta", "cta": True, "text": "Comment SMILE, and I'll set this up for your clinic.", "hl": ["smile"], "items": []},
    ]}

S['realestate'] = {
    "id": "realestate", "business": "Nyumba Realty", "avatar": "house", "cta": "HOME", "ctaTitle": "Want this for *your listings?*",
    "kinds": [["Rentals", "house"], ["Sales", "tag"], ["Agents", "users"]],
    "lines": [
        {"id": "hook", "text": "Is this still available? Every agent knows this message. Here's how an AI agent turns it into a viewing.", "headline": "*“Is This Still Available?”*", "hl": ["available", "viewing"], "items": []},
        {"id": "s1", "step": 1, "text": "A buyer taps your listing ad, and asks: is this still available?", "headline": "Buyer messages from an *ad*", "hl": ["listing", "available"],
         "stickers": [["From Instagram ad", "photo", 0]], "items": [{"t": "out", "quote": "3 bedroom · Kilimani · KSh 18.5M", "text": "Is this still available?", "at": -1.8}]},
        {"id": "s2", "step": 2, "text": "In seconds: photos, price, location, and a short video tour.", "headline": "Instant *details*", "hl": ["seconds", "photos", "video"],
         "stickers": [["Replies in seconds", "bolt", 1]], "items": [{"t": "typing", "at": 0, "until": 0.5}, {"t": "media", "kind": "house", "caption": "Yes! 3 bed · 2 bath · Kilimani\nKSh 18.5M · ▶ 1-min video tour", "at": 0.5}]},
        {"id": "s3", "step": 3, "text": "Then three questions. Buying or renting? Budget? When do you want to move?", "headline": "Three *questions*", "hl": ["three", "budget", "move"],
         "stickers": [["Qualified lead", "check", 0]], "items": [{"t": "in", "text": "Buying or renting?", "at": 0.6}, {"t": "out", "text": "Buying", "at": 1.6}, {"t": "in", "text": "Budget?", "at": 2.2}, {"t": "out", "text": "Up to 20M", "at": 2.9}, {"t": "in", "text": "When do you want to move?", "at": 3.3}, {"t": "out", "text": "This month", "at": -0.5}]},
        {"id": "s4", "step": 4, "text": "Buying, in budget, this month. It's flagged as a hot lead.", "headline": "*Hot lead*? Flagged", "hl": ["budget", "hot"],
         "stickers": [["Hot leads first", "fire", 1]], "panel": {"t": "lead", "at": 0.8, "name": "Grace W.", "tags": ["Buying", "KSh 20M", "This month"]}, "items": []},
        {"id": "s5", "step": 5, "text": "It offers your free viewing times. Saturday, eleven AM.", "headline": "Book a *viewing*", "hl": ["viewing", "saturday", "eleven"],
         "stickers": [["Your calendar", "calendar", 0]], "items": [{"t": "slots", "at": 0.2, "days": ["Thu 12", "Fri 13", "Sat 14", "Sun 15"], "day": 2, "times": ["9:00 AM", "11:00 AM", "2:00 PM", "4:00 PM"], "taken": [0, 2], "pick": 1, "pickAt": -0.6}]},
        {"id": "s6", "step": 6, "text": "The buyer gets the pin, your name, and what to bring.", "headline": "Location + *your name*", "hl": ["pin", "name"],
         "stickers": [["No back and forth", "chat", 1]], "items": [{"t": "pin", "label": "Viewing · Sat 11:00 AM · Kilimani", "at": 0.2}, {"t": "in", "text": "Your agent: James K. 👋\nBring your ID for the gate.", "at": 1.2}]},
        {"id": "s7", "step": 7, "text": "A reminder goes out the day before. One to confirm, two to reschedule.", "headline": "Reminder *the day before*", "hl": ["reminder", "confirm"],
         "stickers": [["Fewer no-shows", "shield", 0]], "items": [{"t": "in", "text": "⏰ Viewing tomorrow, 11:00 AM.\nReply 1 to confirm, 2 to reschedule.", "at": 0.3}, {"t": "out", "text": "1", "at": -1.0}]},
        {"id": "s8", "step": 8, "text": "After the viewing, it asks: what did you think?", "headline": "After: *“What did you think?”*", "hl": ["think"],
         "stickers": [["Feedback captured", "star", 1]], "items": [{"t": "in", "text": "How was the viewing? What did you think?", "at": 0.6}, {"t": "out", "text": "Loved it, but I need a bigger garden", "at": -0.8}]},
        {"id": "s9", "step": 9, "text": "Not quite right? It sends three similar homes.", "headline": "Sends *similar* homes", "hl": ["three", "similar"],
         "stickers": [["Never lose the lead", "heart", 0]], "items": [{"t": "media", "kind": "house2", "caption": "4 bed · big garden · Lavington\nKSh 19.8M", "at": 0.4}]},
        {"id": "s10", "step": 10, "text": "Ready to talk numbers? One tap brings you in.", "headline": "You *close the deal*", "hl": ["numbers", "one"],
         "stickers": [["You take over", "users", 1]], "items": [{"t": "handoff", "name": "James K.", "at": 0.6}]},
        {"id": "cta", "cta": True, "text": "Comment HOME, and I'll set this up for your listings.", "hl": ["home"], "items": []},
    ]}

S['designer'] = {
    "id": "designer", "business": "Luxe Closet KE", "avatar": "bag", "cta": "SHOP", "ctaTitle": "Want this for *your store?*",
    "kinds": [["Bags", "bag"], ["Shoes", "shoe"], ["Perfume", "perfume"]],
    "lines": [
        {"id": "hook", "text": "How designer sellers answer price, a hundred times a day, without typing.", "headline": "*“Price?”* Answered Automatically", "hl": ["price", "hundred", "typing"], "items": []},
        {"id": "s1", "step": 1, "text": "A customer sends a screenshot of a bag, and one word. Price?", "headline": "Customer sends a *screenshot*", "hl": ["screenshot", "price"],
         "stickers": [["From Instagram", "photo", 0]], "items": [{"t": "outimg", "kind": "bag", "text": "Price?", "at": -2.4}]},
        {"id": "s2", "step": 2, "text": "The AI finds it in your catalog. Price, colours, sizes, photos.", "headline": "AI finds the *item*", "hl": ["catalog", "price", "photos"],
         "stickers": [["Replies in seconds", "bolt", 1]], "items": [{"t": "typing", "at": 0, "until": 0.5}, {"t": "media", "kind": "bag", "caption": "Monogram tote · KSh 18,500\nColours: Black, Tan · Sizes: M, L", "at": 0.5}]},
        {"id": "s3", "step": 3, "text": "Only what's actually in stock. Black, medium.", "headline": "Only what's *in stock*", "hl": ["stock", "black"],
         "stickers": [["No “sorry, sold out”", "check", 0]], "items": [{"t": "buttons", "labels": ["Black · M  (2 left)", "Black · L  (1 left)", "Tan · M  (sold out)"], "at": 0.3, "pick": 0, "pickAt": -0.7, "dim": [2]}]},
        {"id": "s4", "step": 4, "text": "It sends the authenticity card, and close up photos.", "headline": "*Proof* it's real", "hl": ["authenticity", "photos"],
         "stickers": [["Builds trust", "shield", 1]], "items": [{"t": "media", "kind": "cert", "caption": "Authenticity card + close-ups ✔", "at": 0.4}]},
        {"id": "s5", "step": 5, "text": "She pays with M-Pesa, right in the chat.", "headline": "Pays with *M-Pesa*", "hl": ["m-pesa", "chat"],
         "stickers": [["Paid in seconds", "check", 0]], "items": [{"t": "mpesa", "label": "Monogram tote", "amount": "KSh 18,500", "at": 0.2, "paidAt": -0.6}]},
        {"id": "s6", "step": 6, "text": "It takes her address, and delivery time.", "headline": "*Delivery* details", "hl": ["address", "delivery"],
         "stickers": [["No back and forth", "chat", 1]], "items": [{"t": "in", "text": "Where should we deliver?", "at": 0.2}, {"t": "out", "text": "Westlands, tomorrow after 2 PM", "at": -0.7}]},
        {"id": "s7", "step": 7, "text": "Packed. Out for delivery. Delivered. She sees every step.", "headline": "*Tracking* updates", "hl": ["packed", "delivered", "every"],
         "stickers": [["Fewer “where is it?”", "truck", 0]], "items": [{"t": "track", "steps": ["Packed", "Out for delivery", "Delivered"], "at": 0.1, "doneAt": [0.3, 1.2, 2.3]}]},
        {"id": "s8", "step": 8, "text": "Sold out in a colour? She joins the waitlist, and gets a message when it's back.", "headline": "Sold out? *Waitlist*", "hl": ["sold", "waitlist", "back"],
         "stickers": [["Never lose the sale", "bell", 1]], "items": [{"t": "in", "text": "Tan is sold out. Want a message when it's back?", "at": 0.6}, {"t": "out", "text": "Yes please", "at": 2.2}, {"t": "in", "text": "🔔 Tan tote is back in stock!", "at": -1.0}]},
        {"id": "s9", "step": 9, "text": "Next week, she's first to hear about the new drop.", "headline": "*New drops* first", "hl": ["first", "drop"],
         "stickers": [["Repeat buyers", "heart", 0]], "items": [{"t": "media", "kind": "shoe", "caption": "New drop 🔥 Friday 6 PM\nYou're on the early list", "at": 0.4}]},
        {"id": "s10", "step": 10, "text": "Want to talk to you? One tap brings you in.", "headline": "Want a person? *One tap.*", "hl": ["one"],
         "stickers": [["You take over", "users", 1]], "items": [{"t": "handoff", "name": "Shiro (owner)", "at": 0.6}]},
        {"id": "cta", "cta": True, "text": "Comment SHOP, and I'll set this up for your store.", "hl": ["shop"], "items": []},
    ]}

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for k, v in S.items():
        (OUT / f'{k}.json').write_text(json.dumps(v, indent=1, ensure_ascii=False))
    print('wrote', ', '.join(S))
