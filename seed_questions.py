"""
Seed script: inserts demo mock tests + 10 questions each for A and D units.
Run from: d:\2-2\Final Project\backend
  .\.venv\Scripts\python seed_questions.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from app.database import SessionLocal, engine
from app import models

models.Base.metadata.create_all(bind=engine)

# ─── question banks ──────────────────────────────────────────────────────────

A_QUESTIONS_SET1 = [
    {
        "question": "আলোর গতি শূন্যস্থানে কত?",
        "option_a": "3 × 10⁸ m/s",
        "option_b": "3 × 10⁶ m/s",
        "option_c": "3 × 10¹⁰ m/s",
        "option_d": "3 × 10⁴ m/s",
        "correct": "A",
    },
    {
        "question": "কার্বনের পারমাণবিক সংখ্যা কত?",
        "option_a": "6",
        "option_b": "8",
        "option_c": "12",
        "option_d": "4",
        "correct": "A",
    },
    {
        "question": "জীবনের মৌলিক একক কোনটি?",
        "option_a": "টিস্যু",
        "option_b": "অঙ্গ",
        "option_c": "কোষ",
        "option_d": "অণু",
        "correct": "C",
    },
    {
        "question": "sin 30° এর মান কত?",
        "option_a": "√3/2",
        "option_b": "1/2",
        "option_c": "1/√2",
        "option_d": "1",
        "correct": "B",
    },
    {
        "question": "নিউটনের প্রথম সূত্র কোনটি?",
        "option_a": "F = ma",
        "option_b": "প্রতিটি ক্রিয়ার সমান ও বিপরীত প্রতিক্রিয়া আছে",
        "option_c": "বাহ্যিক বল না থাকলে স্থির বস্তু স্থির থাকে",
        "option_d": "গতি = বেগ × সময়",
        "correct": "C",
    },
    {
        "question": "পানির রাসায়নিক সংকেত কী?",
        "option_a": "H₂O₂",
        "option_b": "HO",
        "option_c": "H₂O",
        "option_d": "H₃O",
        "correct": "C",
    },
    {
        "question": "সালোকসংশ্লেষণে উদ্ভিদ কোন গ্যাস নির্গত করে?",
        "option_a": "CO₂",
        "option_b": "N₂",
        "option_c": "H₂",
        "option_d": "O₂",
        "correct": "D",
    },
    {
        "question": "f(x) = x² হলে f'(x) কত?",
        "option_a": "x",
        "option_b": "2",
        "option_c": "2x",
        "option_d": "x²",
        "correct": "C",
    },
    {
        "question": "বলের SI একক কী?",
        "option_a": "জুল",
        "option_b": "নিউটন",
        "option_c": "ওয়াট",
        "option_d": "পাস্কাল",
        "correct": "B",
    },
    {
        "question": "বিশুদ্ধ পানির pH মান কত?",
        "option_a": "6",
        "option_b": "8",
        "option_c": "14",
        "option_d": "7",
        "correct": "D",
    },
]

A_QUESTIONS_SET2 = [
    {
        "question": "মহাকর্ষ ধ্রুবক G-এর মান কত?",
        "option_a": "6.67 × 10⁻¹¹ N m² kg⁻²",
        "option_b": "9.8 m/s²",
        "option_c": "6.02 × 10²³",
        "option_d": "1.6 × 10⁻¹⁹ C",
        "correct": "A",
    },
    {
        "question": "ক্লোরিনের পর্যায় সারণিতে কততম পর্যায়ে অবস্থান?",
        "option_a": "পর্যায় 2",
        "option_b": "পর্যায় 3",
        "option_c": "পর্যায় 4",
        "option_d": "পর্যায় 1",
        "correct": "B",
    },
    {
        "question": "কোষের শক্তিঘর বলা হয় কোন অঙ্গাণুকে?",
        "option_a": "রাইবোজোম",
        "option_b": "নিউক্লিয়াস",
        "option_c": "মাইটোকন্ড্রিয়া",
        "option_d": "গলজি বস্তু",
        "correct": "C",
    },
    {
        "question": "cos 60° এর মান কত?",
        "option_a": "√3/2",
        "option_b": "1/√2",
        "option_c": "0",
        "option_d": "1/2",
        "correct": "D",
    },
    {
        "question": "তড়িৎচুম্বকীয় বর্ণালীতে সর্বোচ্চ কম্পাঙ্কের তরঙ্গ কোনটি?",
        "option_a": "দৃশ্যমান আলো",
        "option_b": "গামা রশ্মি",
        "option_c": "রেডিও তরঙ্গ",
        "option_d": "অবলোহিত রশ্মি",
        "correct": "B",
    },
    {
        "question": "পর্যায় সারণির ২য় পর্যায়ে নিষ্ক্রিয় গ্যাস কোনটি?",
        "option_a": "আর্গন",
        "option_b": "হিলিয়াম",
        "option_c": "নিয়ন",
        "option_d": "ক্রিপ্টন",
        "correct": "C",
    },
    {
        "question": "DNA-তে কতটি নাইট্রোজেন ক্ষারক আছে?",
        "option_a": "3",
        "option_b": "5",
        "option_c": "2",
        "option_d": "4",
        "correct": "D",
    },
    {
        "question": "∫2x dx = ?",
        "option_a": "x + C",
        "option_b": "2 + C",
        "option_c": "x² + C",
        "option_d": "2x² + C",
        "correct": "C",
    },
    {
        "question": "ওহমের সূত্র অনুযায়ী R = ?",
        "option_a": "V × I",
        "option_b": "I / V",
        "option_c": "V / I",
        "option_d": "V + I",
        "correct": "C",
    },
    {
        "question": "অক্সিজেনের পারমাণবিক ভর কত?",
        "option_a": "14",
        "option_b": "12",
        "option_c": "18",
        "option_d": "16",
        "correct": "D",
    },
]

D_QUESTIONS_SET1 = [
    {
        "question": "DNA-এর পূর্ণরূপ কী?",
        "option_a": "Deoxyribonucleic Acid",
        "option_b": "Diribonucleic Acid",
        "option_c": "Deoxyribose Nuclear Acid",
        "option_d": "Dioxy Nucleic Acid",
        "correct": "A",
    },
    {
        "question": "মাইটোসিস কোষ বিভাজনে ক্রোমোজোম সংখ্যার কী পরিবর্তন হয়?",
        "option_a": "অর্ধেক হয়",
        "option_b": "দ্বিগুণ হয়",
        "option_c": "অপরিবর্তিত থাকে",
        "option_d": "চারগুণ হয়",
        "correct": "C",
    },
    {
        "question": "সালোকসংশ্লেষণ প্রক্রিয়ায় কোন শক্তি রাসায়নিক শক্তিতে রূপান্তরিত হয়?",
        "option_a": "তাপশক্তি",
        "option_b": "আলোকশক্তি",
        "option_c": "যান্ত্রিক শক্তি",
        "option_d": "বৈদ্যুতিক শক্তি",
        "correct": "B",
    },
    {
        "question": "রক্তের লোহিত রক্তকণিকায় কোন প্রোটিন অক্সিজেন বহন করে?",
        "option_a": "ইনসুলিন",
        "option_b": "অ্যালবুমিন",
        "option_c": "হিমোগ্লোবিন",
        "option_d": "ফাইব্রিনোজেন",
        "correct": "C",
    },
    {
        "question": "কোষের শক্তি মুদ্রা বলা হয় কোনটিকে?",
        "option_a": "DNA",
        "option_b": "RNA",
        "option_c": "ATP",
        "option_d": "ADP",
        "correct": "C",
    },
    {
        "question": "মিয়োসিস কোষ বিভাজনে ক্রোমোজোম সংখ্যা কত হয়?",
        "option_a": "দ্বিগুণ",
        "option_b": "তিনগুণ",
        "option_c": "অপরিবর্তিত",
        "option_d": "অর্ধেক",
        "correct": "D",
    },
    {
        "question": "কোন গ্রন্থিতে ইনসুলিন তৈরি হয়?",
        "option_a": "যকৃৎ",
        "option_b": "অগ্ন্যাশয়",
        "option_c": "বৃক্ক",
        "option_d": "থাইরয়েড গ্রন্থি",
        "correct": "B",
    },
    {
        "question": "উদ্ভিদের মূলে পানি শোষণের প্রধান প্রক্রিয়া কোনটি?",
        "option_a": "ব্যাপন",
        "option_b": "সক্রিয় পরিবহন",
        "option_c": "অভিস্রবণ",
        "option_d": "পরিস্রবণ",
        "correct": "C",
    },
    {
        "question": "মানবদেহে মোট ক্রোমোজোম সংখ্যা কত?",
        "option_a": "23",
        "option_b": "46",
        "option_c": "48",
        "option_d": "44",
        "correct": "B",
    },
    {
        "question": "ক্লোরোফিল কোন অঙ্গাণুতে পাওয়া যায়?",
        "option_a": "মাইটোকন্ড্রিয়া",
        "option_b": "ক্লোরোপ্লাস্ট",
        "option_c": "রাইবোজোম",
        "option_d": "নিউক্লিয়াস",
        "correct": "B",
    },
]

D_QUESTIONS_SET2 = [
    {
        "question": "মানবদেহের দীর্ঘতম কোষ কোনটি?",
        "option_a": "লোহিত রক্তকণিকা",
        "option_b": "স্নায়ুকোষ (নিউরন)",
        "option_c": "পেশীকোষ",
        "option_d": "যকৃৎ কোষ",
        "correct": "B",
    },
    {
        "question": "হৃৎপিণ্ডের কোন প্রকোষ্ঠ থেকে অক্সিজেনযুক্ত রক্ত সারাদেহে পাম্প হয়?",
        "option_a": "ডান নিলয়",
        "option_b": "বাম অলিন্দ",
        "option_c": "বাম নিলয়",
        "option_d": "ডান অলিন্দ",
        "correct": "C",
    },
    {
        "question": "সবাত শ্বসনে গ্লুকোজের পূর্ণ জারণে কত অণু ATP তৈরি হয়?",
        "option_a": "2",
        "option_b": "36",
        "option_c": "38",
        "option_d": "24",
        "correct": "C",
    },
    {
        "question": "বৃক্কের কার্যকরী একক কোনটি?",
        "option_a": "নেফ্রন",
        "option_b": "অ্যালভিওলাস",
        "option_c": "ভিলাই",
        "option_d": "নিউরন",
        "correct": "A",
    },
    {
        "question": "দ্বিপদ নামকরণ পদ্ধতির প্রবর্তক কে?",
        "option_a": "চার্লস ডারউইন",
        "option_b": "লুই পাস্তুর",
        "option_c": "কার্ল লিনিয়াস",
        "option_d": "গ্রেগর মেন্ডেল",
        "correct": "C",
    },
    {
        "question": "ভাইরাসের বংশগতির বাহক কোনটি?",
        "option_a": "কোষপ্রাচীর",
        "option_b": "DNA বা RNA",
        "option_c": "প্রোটিন আবরণ",
        "option_d": "মাইটোকন্ড্রিয়া",
        "correct": "B",
    },
    {
        "question": "মেন্ডেলের প্রথম সূত্র কোনটি?",
        "option_a": "পৃথকীভবন সূত্র",
        "option_b": "স্বাধীন বিন্যাস সূত্র",
        "option_c": "প্রভাব সূত্র",
        "option_d": "সংযোজন সূত্র",
        "correct": "A",
    },
    {
        "question": "খাদ্যশৃঙ্খলে সর্বপ্রথম শক্তি উৎপাদনকারী জীব কোনটি?",
        "option_a": "শিকারি প্রাণী",
        "option_b": "তৃণভোজী",
        "option_c": "উৎপাদক (সবুজ উদ্ভিদ)",
        "option_d": "বিয়োজক",
        "correct": "C",
    },
    {
        "question": "থাইরয়েড গ্রন্থি থেকে নিঃসৃত হরমোনের নাম কী?",
        "option_a": "ইনসুলিন",
        "option_b": "অ্যাড্রিনালিন",
        "option_c": "থাইরক্সিন",
        "option_d": "এস্ট্রোজেন",
        "correct": "C",
    },
    {
        "question": "রাইবোজোমের প্রধান কাজ কী?",
        "option_a": "শক্তি উৎপাদন",
        "option_b": "প্রোটিন সংশ্লেষণ",
        "option_c": "চর্বি পরিপাক",
        "option_d": "বর্জ্য নিষ্কাশন",
        "correct": "B",
    },
]

# ─── tests metadata ───────────────────────────────────────────────────────────

TESTS = [
    {"title": "A Unit 2024-25", "unit": "A", "year": 2025, "duration_mins": 60, "total_marks": 100},
    {"title": "A Unit 2023-24", "unit": "A", "year": 2024, "duration_mins": 60, "total_marks": 100},
    {"title": "D Unit 2024-25", "unit": "D", "year": 2025, "duration_mins": 60, "total_marks": 100},
    {"title": "D Unit 2023-24", "unit": "D", "year": 2024, "duration_mins": 60, "total_marks": 100},
]

QUESTIONS_MAP = {
    "A Unit 2024-25": A_QUESTIONS_SET1,
    "A Unit 2023-24": A_QUESTIONS_SET2,
    "D Unit 2024-25": D_QUESTIONS_SET1,
    "D Unit 2023-24": D_QUESTIONS_SET2,
}

# ─── seed ─────────────────────────────────────────────────────────────────────

def seed():
    db = SessionLocal()
    try:
        inserted_tests = 0
        inserted_questions = 0

        for t in TESTS:
            existing = db.query(models.MockTest).filter_by(title=t["title"]).first()
            if existing:
                test_obj = existing
                print(f"  [skip] MockTest already exists: {t['title']} (id={test_obj.id})")
            else:
                test_obj = models.MockTest(**t)
                db.add(test_obj)
                db.flush()          # get the new id before commit
                inserted_tests += 1
                print(f"  [add]  MockTest inserted: {t['title']} (id={test_obj.id})")

            # For D-unit tests: always replace questions so Biology content stays current.
            # For other units: skip if already seeded.
            q_count = db.query(models.Question).filter_by(test_id=test_obj.id).count()
            if q_count >= 10 and test_obj.unit != 'D':
                print(f"         Questions already present ({q_count}), skipping.")
                continue
            if q_count > 0 and test_obj.unit == 'D':
                db.query(models.Question).filter_by(test_id=test_obj.id).delete()
                db.flush()
                print(f"         Deleted {q_count} existing D-unit question(s) — replacing with Biology questions.")

            for q in QUESTIONS_MAP[t["title"]]:
                db.add(models.Question(
                    test_id=test_obj.id,
                    question=q["question"],
                    option_a=q["option_a"],
                    option_b=q["option_b"],
                    option_c=q["option_c"],
                    option_d=q["option_d"],
                    correct=q["correct"],
                    marks=1,
                    neg_marks=0.25,
                ))
                inserted_questions += 1

        db.commit()
        print(f"\nDone. Added {inserted_tests} test(s) and {inserted_questions} question(s).")

    except Exception as e:
        db.rollback()
        print(f"Error: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    seed()
