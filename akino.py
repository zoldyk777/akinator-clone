import streamlit as st
import json
import os
from typing import List, Dict

KB_FILE = "char.json"

DEFAULT_KB = {
    "questions": [
        "Is the character real?",
        "Is the character from a TV series?",
        "Is the character male?",
        "Is the character from a video game?",
        "Is the character fictional?",
        "Is the character animated?",
        "Is the character older than 30 (in story/world)?",
        "Is the character a superhero?",
        "Is the character from a book?",
        "Is the character known for comedy?"
    ],
    "characters": [
        {"name": "Sherlock Holmes",
         "answers": ["no", "no", "male", "no", "yes", "no", "yes", "no", "yes", "no"]},
        {"name": "Mario",
         "answers": ["no", "no", "male", "yes", "yes", "no", "no", "no", "no", "no"]},
        {"name": "Homer Simpson",
         "answers": ["no", "yes", "male", "no", "yes", "yes", "yes", "no", "no", "yes"]},
        {"name": "Naruto Uzumaki",
         "answers": ["no", "yes", "male", "no", "yes", "no", "no", "no", "no", "no"]}
    ]
}

VALID_ANSWERS = ["yes", "no", "unknown"]


def load_kb(path: str = KB_FILE) -> Dict:
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_KB, f, indent=2)
        return DEFAULT_KB.copy()
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_kb(kb: Dict, path: str = KB_FILE):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(kb, f, indent=2)


def score_characters(kb: Dict, answers: List[str]) -> List[Dict]:
    scores = []
    questions = kb["questions"]
    for ch in kb["characters"]:
        ch_answers = ch.get("answers", [])
        score = 0
        for i, q in enumerate(questions):
            if i >= len(answers):
                break
            user_ans = answers[i]
            if user_ans == "unknown":
                continue
            if i >= len(ch_answers):
                continue
            ch_ans = ch_answers[i]
            if ch_ans == user_ans:
                score += 1
            else:
                score -= 1
        scores.append({"name": ch["name"], "score": score})
    scores.sort(key=lambda x: x["score"], reverse=True)
    return scores


st.set_page_config(page_title="Akinator Clone", layout="centered")
st.title("🧠 the guesser ")

kb = load_kb()
character_names = [c["name"] for c in kb.get("characters", [])]
st.subheader("Think of any character")
if character_names:
    st.write(", ".join(character_names))
else:
    st.write("_No characters in the knowledge base yet._")
st.write("---")

st.write("Think of a character and answer the questions. I'll try to guess!")

questions = kb.get("questions", [])
characters = kb.get("characters", [])

if "q_index" not in st.session_state:
    st.session_state.q_index = 0
if "answers" not in st.session_state:
    st.session_state.answers = ["unknown"] * len(questions)
if "guessed" not in st.session_state:
    st.session_state.guessed = False
if "finished" not in st.session_state:
    st.session_state.finished = False

col1, col2 = st.columns([3, 1])
with col1:
    if st.session_state.q_index < len(questions) and not st.session_state.finished:
        q = questions[st.session_state.q_index]
        st.markdown(f"**Q{st.session_state.q_index+1}: {q}**")
        ans = st.radio("Answer:", options=VALID_ANSWERS, index=0, key=f"radio_{st.session_state.q_index}")
        st.session_state.answers[st.session_state.q_index] = ans
        if st.button("Next"):
            st.session_state.q_index += 1
    else:
        st.session_state.finished = True

with col2:
    if st.button("Reset"):
        st.session_state.q_index = 0
        st.session_state.answers = ["unknown"] * len(questions)
        st.session_state.guessed = False
        st.session_state.finished = False

st.write("---")

answered_count = sum(1 for a in st.session_state.answers if a != "unknown")
st.progress(answered_count / max(1, len(questions)))
st.write(f"Answered {answered_count} of {len(questions)} questions")

if st.session_state.finished and not st.session_state.guessed:
    scores = score_characters(kb, st.session_state.answers)
    top = scores[:3]
    if not top:
        st.write("I don't have any characters in my knowledge base.")
    else:
        st.write("## My top guesses")
        for i, t in enumerate(top, start=1):
            st.write(f"{i}. **{t['name']}** (score: {t['score']})")
        guess = top[0]
        st.write("---")
        st.markdown(f"### I guess: **{guess['name']}** — is that correct?")
        col_yes, col_no = st.columns(2)
        with col_yes:
            if st.button("Yes, correct"):
                st.success("Yay! I guessed it.")
                st.session_state.guessed = True
        with col_no:
            if st.button("No, wrong"):
                st.session_state.guessed = True
                st.write("Oh no — help me learn!")
                new_name = st.text_input("Who were you thinking of?", key="new_name")
                if new_name:
                    st.write("Please answer the questions for this character so I can learn.")
                    new_answers = []
                    for i, q in enumerate(questions):
                        a = st.radio(q, options=VALID_ANSWERS, index=0, key=f"learn_{i}")
                        new_answers.append(a)
                    if st.button("Add to knowledge base"):
                        kb.setdefault("characters", []).append({"name": new_name, "answers": new_answers})
                        save_kb(kb)
                        st.success(f"Thanks! I learned {new_name}.")

