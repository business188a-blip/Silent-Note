"""
SilentNote – Environment Check
Run: python check_env.py
"""

results = []

def check(label, fn):
    try:
        fn()
        results.append(("OK", label))
    except Exception as e:
        results.append(("FAIL", f"{label}  -->  {e}"))

check("PyQt6",                  lambda: __import__("PyQt6.QtWidgets"))
check("PyTorch",                lambda: __import__("torch"))
check("Whisper",                lambda: __import__("whisper"))
check("spaCy",                  lambda: __import__("spacy"))
check("spaCy model",            lambda: __import__("spacy").load("en_core_web_sm"))
check("NLTK",                   lambda: __import__("nltk"))
check("PyAudio",                lambda: __import__("pyaudio"))
check("NumPy",                  lambda: __import__("numpy"))
check("OpenCV",                 lambda: __import__("cv2"))
check("Pillow",                 lambda: __import__("PIL"))
check("ReportLab",              lambda: __import__("reportlab"))
check("python-docx",            lambda: __import__("docx"))

print()
print("=" * 52)
print("  SilentNote – Environment Check")
print("=" * 52)
all_ok = True
for status, label in results:
    icon = "[OK]  " if status == "OK" else "[FAIL]"
    print(f"  {icon}  {label}")
    if status == "FAIL":
        all_ok = False
print("=" * 52)
if all_ok:
    print("  All passed. Run: python main.py")
else:
    print("  Fix failures above before running.")
print()
