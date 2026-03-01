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
        "question": "দ্বৈত লিখন পদ্ধতিতে প্রতিটি লেনদেনে কমপক্ষে কতটি হিসাব প্রভাবিত হয়?",
        "option_a": "একটি",
        "option_b": "তিনটি",
        "option_c": "দুটি",
        "option_d": "চারটি",
        "correct": "C",
    },
    {
        "question": "চাহিদার সূত্র অনুযায়ী দাম বাড়লে চাহিদা কী হয়?",
        "option_a": "বাড়ে",
        "option_b": "অপরিবর্তিত থাকে",
        "option_c": "কমে",
        "option_d": "দ্বিগুণ হয়",
        "correct": "C",
    },
    {
        "question": "SWOT বিশ্লেষণে 'W' কী বোঝায়?",
        "option_a": "Worth",
        "option_b": "Weakness",
        "option_c": "Wealth",
        "option_d": "Workflow",
        "correct": "B",
    },
    {
        "question": "চলতি অনুপাত (Current Ratio) এর সূত্র কোনটি?",
        "option_a": "মোট সম্পদ / মোট দায়",
        "option_b": "চলতি সম্পদ / চলতি দায়",
        "option_c": "নিট মুনাফা / বিক্রয়",
        "option_d": "মোট সম্পদ / চলতি দায়",
        "correct": "B",
    },
    {
        "question": "সরল রেখার অবচয় পদ্ধতিতে প্রতি বছর অবচয় কেমন হয়?",
        "option_a": "বাড়তে থাকে",
        "option_b": "শূন্য হয়",
        "option_c": "কমতে থাকে",
        "option_d": "সমান থাকে",
        "correct": "D",
    },
    {
        "question": "GDP-এর পূর্ণরূপ কী?",
        "option_a": "Gross Domestic Product",
        "option_b": "General Domestic Price",
        "option_c": "Gross Development Plan",
        "option_d": "General Development Product",
        "correct": "A",
    },
    {
        "question": "হার্জবার্গের দ্বি-উপাদান তত্ত্বে অনুপ্রেরণামূলক উপাদান কোনটি?",
        "option_a": "বেতন",
        "option_b": "কর্মপরিবেশ",
        "option_c": "কাজের স্বীকৃতি",
        "option_d": "তত্ত্বাবধান",
        "correct": "C",
    },
    {
        "question": "ব্রেক-ইভেন পয়েন্টে ব্যবসার অবস্থা কী?",
        "option_a": "লাভ হয়",
        "option_b": "ক্ষতি হয়",
        "option_c": "লাভও নেই, ক্ষতিও নেই",
        "option_d": "উৎপাদন বন্ধ হয়",
        "correct": "C",
    },
    {
        "question": "ব্যালেন্সশিটের মূল সমীকরণ কোনটি?",
        "option_a": "সম্পদ = দায় − মূলধন",
        "option_b": "সম্পদ = দায় + মালিকের সত্ত্ব",
        "option_c": "মুনাফা = আয় − ব্যয়",
        "option_d": "দায় = সম্পদ + মূলধন",
        "correct": "B",
    },
    {
        "question": "মুদ্রাস্ফীতি বলতে কী বোঝায়?",
        "option_a": "মুদ্রার মান বৃদ্ধি",
        "option_b": "পণ্যের মূল্য স্থির থাকা",
        "option_c": "সাধারণ মূল্যস্তরের ক্রমাগত বৃদ্ধি",
        "option_d": "সরকারের রাজস্ব বৃদ্ধি",
        "correct": "C",
    },
]

D_QUESTIONS_SET2 = [
    {
        "question": "সুনাম (Goodwill) কোন ধরনের সম্পদ?",
        "option_a": "চলতি সম্পদ",
        "option_b": "অদৃশ্য সম্পদ",
        "option_c": "স্থায়ী দৃশ্যমান সম্পদ",
        "option_d": "তরল সম্পদ",
        "correct": "B",
    },
    {
        "question": "সুযোগ ব্যয় (Opportunity Cost) বলতে কী বোঝায়?",
        "option_a": "উৎপাদন ব্যয়",
        "option_b": "সর্বোত্তম বিকল্প থেকে বঞ্চিত সুবিধা",
        "option_c": "পণ্য বিক্রয় মূল্য",
        "option_d": "মোট বিনিয়োগ",
        "correct": "B",
    },
    {
        "question": "মাসলোর চাহিদা অনুক্রমের শীর্ষে কোনটি?",
        "option_a": "শারীরিক চাহিদা",
        "option_b": "নিরাপত্তা চাহিদা",
        "option_c": "আত্মপ্রকাশের চাহিদা",
        "option_d": "সামাজিক চাহিদা",
        "correct": "C",
    },
    {
        "question": "কার্যকরী মূলধন (Working Capital) এর সূত্র কোনটি?",
        "option_a": "চলতি সম্পদ − চলতি দায়",
        "option_b": "মোট সম্পদ − মোট দায়",
        "option_c": "দীর্ঘমেয়াদী সম্পদ − দীর্ঘমেয়াদী দায়",
        "option_d": "নিট মুনাফা + অবচয়",
        "correct": "A",
    },
    {
        "question": "রেওয়ামিল (Trial Balance) তৈরির প্রধান উদ্দেশ্য কী?",
        "option_a": "মুনাফা নির্ণয়",
        "option_b": "হিসাবের গাণিতিক নির্ভুলতা যাচাই",
        "option_c": "নগদ প্রবাহ নির্ণয়",
        "option_d": "সম্পদ মূল্যায়ন",
        "correct": "B",
    },
    {
        "question": "চাহিদার স্থিতিস্থাপকতা (Elasticity of Demand) পরিমাপ করে কী?",
        "option_a": "দামের পরিবর্তনে চাহিদার পরিবর্তনের হার",
        "option_b": "উৎপাদনের পরিবর্তনের হার",
        "option_c": "সরবরাহের পরিবর্তনের হার",
        "option_d": "আয়ের পরিবর্তনের হার",
        "correct": "A",
    },
    {
        "question": "MBO-এর পূর্ণরূপ কী?",
        "option_a": "Marketing by Objectives",
        "option_b": "Management by Objectives",
        "option_c": "Monitoring Business Operations",
        "option_d": "Managing Budget Outcomes",
        "correct": "B",
    },
    {
        "question": "NPV (Net Present Value) ধনাত্মক হলে প্রকল্পটি কী ইঙ্গিত করে?",
        "option_a": "প্রকল্পটি লোকসানজনক",
        "option_b": "প্রকল্পটি গ্রহণযোগ্য নয়",
        "option_c": "প্রকল্পটি গ্রহণযোগ্য ও লাভজনক",
        "option_d": "প্রকল্পটি ব্রেক-ইভেনে আছে",
        "correct": "C",
    },
    {
        "question": "আয় স্বীকৃতির নীতি অনুযায়ী রাজস্ব কখন স্বীকৃত হয়?",
        "option_a": "নগদ প্রাপ্তির সময়",
        "option_b": "বিক্রয় আদেশ প্রাপ্তির সময়",
        "option_c": "পণ্য বা সেবা হস্তান্তরের সময়",
        "option_d": "চুক্তি স্বাক্ষরের সময়",
        "correct": "C",
    },
    {
        "question": "নিখুঁত প্রতিযোগিতামূলক বাজারে বিক্রেতার সংখ্যা কেমন?",
        "option_a": "একজন",
        "option_b": "কয়েকজন",
        "option_c": "অসংখ্য",
        "option_d": "দুইজন",
        "correct": "C",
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

            # check if questions already seeded for this test
            q_count = db.query(models.Question).filter_by(test_id=test_obj.id).count()
            if q_count >= 10:
                print(f"         Questions already present ({q_count}), skipping.")
                continue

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
